#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import wave
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Literal

try:
    import edge_tts
except ImportError:
    edge_tts = None

TAG_RE = re.compile(r"\[\[(.*?)\]\]", re.DOTALL)
COMMENT_RE = re.compile(r"(?m)^\s*#.*(?:\n|$)")
DUAL_RE = re.compile(r"\[\[dual(?:\s+(?P<opts>[^\]]*))?\]\](?P<body>.*?)\[\[/dual\]\]", re.I | re.S)
LANE_RE = re.compile(
    r"\[\[(?P<side>left|right)(?P<opts>[^\]]*)\]\](?P<body>.*?)(?=\[\[(?:left|right)(?:\s|\])|\Z)",
    re.I | re.S,
)

SAMPLE_RATE = 24_000
CODE_VERSION = 3
SILENCE_DB = -80.0

ACTORS = {
    "fenna": "nl-NL-FennaNeural",
    "lief": "nl-NL-FennaNeural",
    "colette": "nl-NL-ColetteNeural",
    "warm": "nl-NL-ColetteNeural",
    "maarten": "nl-NL-MaartenNeural",
}

MOODS = {
    "loving":     {"rate": -12, "pitch":   4, "tts_volume": -4, "fx": "warm"},
    "soft":       {"rate": -18, "pitch":   2, "tts_volume": -7, "fx": "intimate"},
    "intimate":   {"rate": -20, "pitch":   5, "tts_volume": -8, "fx": "intimate"},
    "commanding": {"rate":  -5, "pitch": -12, "tts_volume":  0, "fx": "command"},
    "pleading":   {"rate": -17, "pitch":  14, "tts_volume": -6, "fx": "pleading"},
    "focus":      {"rate":  -7, "pitch":  -2, "tts_volume": -3, "fx": "clear"},
    "tension1":   {"rate": -22, "pitch":  -3, "tts_volume": -10, "fx": "tension"},
    "tension2":   {"rate": -15, "pitch":  -7, "tts_volume":  -8, "fx": "tension"},
    "tension3":   {"rate":  -8, "pitch": -11, "tts_volume":  -6, "fx": "tension"},
    "surprise":   {"rate":  24, "pitch":  16, "tts_volume": -4, "fx": "bright"},
    "rapid":      {"rate":  58, "pitch":   5, "tts_volume": -3, "fx": "clear"},
    "awake":      {"rate":  10, "pitch":   4, "tts_volume": -2, "fx": "bright"},
    "neutral":    {"rate":   0, "pitch":   0, "tts_volume": -3, "fx": "clean"},
}

FX_FILTERS = {
    "none": "anull",
    "clean": (
        "highpass=f=65,lowpass=f=11000,"
        "acompressor=threshold=0.12:ratio=1.8:attack=20:release=220"
    ),
    "warm": (
        "highpass=f=65,lowpass=f=9800,"
        "equalizer=f=190:t=q:w=1.1:g=1.8,"
        "equalizer=f=3200:t=q:w=1.2:g=0.8,"
        "acompressor=threshold=0.11:ratio=2:attack=25:release=260"
    ),
    "intimate": (
        "highpass=f=75,lowpass=f=9000,"
        "equalizer=f=240:t=q:w=1.0:g=2.0,"
        "equalizer=f=3800:t=q:w=1.0:g=1.1,"
        "acompressor=threshold=0.10:ratio=2.2:attack=30:release=300"
    ),
    "command": (
        "highpass=f=70,lowpass=f=10500,"
        "equalizer=f=165:t=q:w=1.0:g=2.8,"
        "equalizer=f=2100:t=q:w=1.1:g=1.1,"
        "acompressor=threshold=0.085:ratio=3:attack=6:release=170"
    ),
    "pleading": (
        "highpass=f=90,lowpass=f=10000,"
        "equalizer=f=300:t=q:w=1.2:g=1.0,"
        "equalizer=f=3600:t=q:w=1.0:g=2.0,"
        "acompressor=threshold=0.11:ratio=1.8:attack=35:release=320"
    ),
    "tension": (
        "highpass=f=85,lowpass=f=9300,"
        "equalizer=f=210:t=q:w=1.0:g=1.5,"
        "acompressor=threshold=0.10:ratio=2.4:attack=12:release=220"
    ),
    "clear": (
        "highpass=f=75,lowpass=f=11500,"
        "equalizer=f=2800:t=q:w=1.1:g=1.2,"
        "acompressor=threshold=0.11:ratio=2.1:attack=12:release=180"
    ),
    "bright": (
        "highpass=f=90,lowpass=f=12000,"
        "equalizer=f=3900:t=q:w=1.0:g=1.8,"
        "acompressor=threshold=0.12:ratio=1.8:attack=8:release=140"
    ),
}

NOISE_COLORS = {"white", "pink", "brown", "blue", "violet", "velvet"}


@dataclass
class VoiceState:
    actor: str = "fenna"
    voice: str = "nl-NL-FennaNeural"
    mood: str = "loving"
    rate: int = -12
    pitch: int = 4
    tts_volume: int = -4
    fx: str = "warm"


@dataclass
class State(VoiceState):
    paragraph: int = 700
    left_gain: float = 0.0
    right_gain: float = 0.0
    left_delay: int = 0
    right_delay: int = 0


@dataclass
class Speech:
    kind: Literal["speech"]
    text: str
    state: State


@dataclass
class Pause:
    kind: Literal["pause"]
    milliseconds: int


@dataclass
class Tone:
    kind: Literal["tone"]
    side: str
    frequency: float
    duration_ms: int
    gain: float
    fade_ms: int


@dataclass
class Noise:
    kind: Literal["noise"]
    side: str
    color: str
    duration_ms: int
    gain: float
    fade_ms: int


@dataclass
class Sound:
    kind: Literal["sound"]
    side: str
    file: str
    gain: float
    delay_ms: int
    duration_ms: int | None
    fade_ms: int


@dataclass
class Binaural:
    kind: Literal["binaural"]
    left_frequency: float
    right_frequency: float
    duration_ms: int
    gain: float
    fade_ms: int


@dataclass
class BinauralBed:
    kind: Literal["binaural_bed"]
    left_frequency: float
    right_frequency: float
    gain: float
    fade_ms: int


@dataclass
class Lane:
    side: Literal["left", "right"]
    source_type: Literal["speech", "tone", "noise", "sound"]
    text: str
    voice: VoiceState
    gain: float
    delay_ms: int
    frequency: float | None = None
    color: str | None = None
    file: str | None = None
    duration_ms: int | None = None
    fade_ms: int = 20


@dataclass
class Dual:
    kind: Literal["dual"]
    left: Lane
    right: Lane
    label: str = ""


Segment = Speech | Pause | Tone | Noise | Sound | Binaural | BinauralBed | Dual


def clamp(value: float, low: float, high: float, name: str) -> float:
    if not low <= value <= high:
        raise ValueError(f"{name} moet tussen {low} en {high} liggen; ontvangen: {value}")
    return value


def parse_number(value: str | None, name: str) -> float:
    if value is None:
        raise ValueError(f"{name} heeft een waarde nodig")
    cleaned = value.strip().lower()
    for suffix in ("milliseconds", "millisecond", "msec", "ms", "seconds", "second", "sec", "hz", "db", "%", "s"):
        if cleaned.endswith(suffix):
            cleaned = cleaned[: -len(suffix)].strip()
            break
    return float(cleaned)


def parse_int(value: str | None, name: str) -> int:
    return int(round(parse_number(value, name)))


def parse_duration(value: str | None, name: str = "duration") -> int:
    if value is None:
        raise ValueError(f"{name} heeft een waarde nodig")
    raw = value.strip().lower()
    if raw.endswith("ms"):
        ms = float(raw[:-2])
    elif raw.endswith("s"):
        ms = float(raw[:-1]) * 1000
    else:
        ms = float(raw)
    return int(round(clamp(ms, 1, 3_600_000, name)))


def parse_db(value: str | None, name: str, maximum: float = 0.0) -> float:
    return float(clamp(parse_number(value, name), SILENCE_DB, maximum, name))


def parse_side(value: str | None) -> str:
    if value is None:
        raise ValueError("side heeft left, right of both nodig")
    aliases = {
        "l": "left", "links": "left", "left": "left",
        "r": "right", "rechts": "right", "right": "right",
        "b": "both", "beide": "both", "both": "both", "center": "both", "centre": "both",
    }
    result = aliases.get(value.lower())
    if not result:
        raise ValueError("side moet left, right of both zijn")
    return result


def signed_percent(value: int) -> str:
    return f"{value:+d}%"


def signed_hz(value: int) -> str:
    return f"{value:+d}Hz"


def apply_mood(state: VoiceState, name: str) -> VoiceState:
    name = name.lower()
    if name not in MOODS:
        raise ValueError("onbekende mood: " + name + ". Kies uit: " + ", ".join(sorted(MOODS)))
    preset = MOODS[name]
    state.mood = name
    state.rate = preset["rate"]
    state.pitch = preset["pitch"]
    state.tts_volume = preset["tts_volume"]
    state.fx = preset["fx"]
    return state


def parse_commands(tag: str):
    for token in shlex.split(tag.replace(",", " ")):
        if "=" in token:
            key, value = token.split("=", 1)
            yield key.strip().lower(), value.strip()
        else:
            yield token.strip().lower(), None


def commands_dict(text: str) -> dict[str, str | None]:
    return {key: value for key, value in parse_commands(text)}


def split_long_text(text: str, limit: int = 1450) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    result: list[str] = []
    while len(text) > limit:
        candidates = [
            text.rfind(". ", 0, limit), text.rfind("! ", 0, limit),
            text.rfind("? ", 0, limit), text.rfind("; ", 0, limit),
            text.rfind(", ", 0, limit), text.rfind(" ", 0, limit),
        ]
        cut = max(candidates)
        if cut < limit // 3:
            cut = limit
        result.append(text[: cut + 1].strip())
        text = text[cut + 1 :].strip()
    if text:
        result.append(text)
    return result


def add_text_segments(text: str, state: State, segments: list[Segment]) -> None:
    if not text.strip():
        return
    paragraphs = [p for p in re.split(r"\n\s*\n+", text) if p.strip()]
    for index, paragraph in enumerate(paragraphs):
        paragraph = re.sub(r"\s*\n\s*", " ", paragraph).strip()
        for chunk in split_long_text(paragraph):
            segments.append(Speech("speech", chunk, replace(state)))
        if index < len(paragraphs) - 1:
            segments.append(Pause("pause", state.paragraph))


def copy_voice(state: VoiceState | State) -> VoiceState:
    return VoiceState(
        actor=state.actor,
        voice=state.voice,
        mood=state.mood,
        rate=state.rate,
        pitch=state.pitch,
        tts_volume=state.tts_volume,
        fx=state.fx,
    )


def update_voice_from_options(voice: VoiceState, options: dict[str, str | None]) -> VoiceState:
    voice = replace(voice)
    for key, value in options.items():
        if key in {"actor", "person", "character"}:
            if not value:
                raise ValueError("actor heeft een naam nodig")
            alias = value.lower()
            voice.actor = alias
            voice.voice = ACTORS.get(alias, value)
        elif key == "voice":
            if not value:
                raise ValueError("voice heeft een stem-ID nodig")
            voice.actor = "custom"
            voice.voice = value
        elif key in {"mood", "tone", "emotion"}:
            if not value:
                raise ValueError("mood heeft een naam nodig")
            voice = apply_mood(voice, value)
        elif key in MOODS and value is None:
            voice = apply_mood(voice, key)
        elif key == "rate":
            voice.rate = int(clamp(parse_int(value, "rate"), -80, 200, "rate"))
        elif key == "pitch":
            voice.pitch = int(clamp(parse_int(value, "pitch"), -100, 100, "pitch"))
        elif key in {"tts_volume", "ttsvolume"}:
            voice.tts_volume = int(clamp(parse_int(value, "tts_volume"), -80, 0, "tts_volume"))
        elif key == "fx":
            if not value or value.lower() not in FX_FILTERS:
                raise ValueError("fx moet een van deze zijn: " + ", ".join(sorted(FX_FILTERS)))
            voice.fx = value.lower()
    return voice


def parse_lane(side: str, options_text: str, body: str, inherited: State) -> Lane:
    options = commands_dict(options_text)
    source_type = str(options.get("type") or "").lower()
    if not source_type:
        if options.get("file") or options.get("sound"):
            source_type = "sound"
        elif options.get("noise") or options.get("color"):
            source_type = "noise"
        elif options.get("freq") or options.get("frequency"):
            source_type = "tone"
        else:
            source_type = "speech"
    if source_type not in {"speech", "tone", "noise", "sound"}:
        raise ValueError(f"onbekend lane type: {source_type}")

    voice = update_voice_from_options(copy_voice(inherited), options)
    gain_value = options.get("gain") if options.get("gain") is not None else options.get("volume")
    gain = parse_db(gain_value, f"{side} gain") if gain_value is not None else -3.0
    delay_value = options.get("delay") if options.get("delay") is not None else options.get("start")
    delay_ms = int(clamp(parse_duration(delay_value, f"{side} delay") if delay_value else 0, 0, 60_000, f"{side} delay"))
    fade_ms = int(clamp(parse_duration(options.get("fade"), "fade") if options.get("fade") else 20, 0, 10_000, "fade"))

    duration = parse_duration(options.get("duration"), "duration") if options.get("duration") else None
    frequency = None
    color = None
    file = None

    if source_type == "speech":
        text = re.sub(r"\s+", " ", body).strip()
        if not text:
            raise ValueError(f"{side} speech lane bevat geen tekst")
    elif source_type == "tone":
        frequency = float(clamp(parse_number(options.get("freq") or options.get("frequency"), "frequency"), 20, 18_000, "frequency"))
        duration = duration or 1000
        text = ""
        gain = float(clamp(gain, SILENCE_DB, -6.0, f"{side} tone gain"))
    elif source_type == "noise":
        color = str(options.get("color") or options.get("noise") or "pink").lower()
        if color not in NOISE_COLORS:
            raise ValueError("noise color moet een van deze zijn: " + ", ".join(sorted(NOISE_COLORS)))
        duration = duration or 1000
        text = ""
        gain = float(clamp(gain, SILENCE_DB, -12.0, f"{side} noise gain"))
    else:
        file = str(options.get("file") or options.get("sound") or "").strip()
        if not file:
            raise ValueError(f"{side} sound lane heeft file=... nodig")
        text = ""

    return Lane(
        side=side, source_type=source_type, text=text, voice=voice,
        gain=gain, delay_ms=delay_ms, frequency=frequency, color=color,
        file=file, duration_ms=duration, fade_ms=fade_ms,
    )


def extract_dual_blocks(script: str) -> tuple[str, dict[int, tuple[str, str]]]:
    blocks: dict[int, tuple[str, str]] = {}

    def replacement(match: re.Match[str]) -> str:
        index = len(blocks)
        blocks[index] = (match.group("opts") or "", match.group("body"))
        return f"[[dualref={index}]]"

    while DUAL_RE.search(script):
        script = DUAL_RE.sub(replacement, script, count=1)
    if re.search(r"\[\[dual(?:\s|\])", script, re.I):
        raise ValueError("dual-blok niet correct afgesloten met [[/dual]]")
    return script, blocks


def pan_to_gains(pan: float) -> tuple[float, float]:
    pan = clamp(pan, -1.0, 1.0, "pan")
    angle = (pan + 1.0) * math.pi / 4.0
    left = max(math.cos(angle), 0.0001)
    right = max(math.sin(angle), 0.0001)
    return 20.0 * math.log10(left), 20.0 * math.log10(right)


def parse_script(script: str) -> list[Segment]:
    script = COMMENT_RE.sub("", script)
    state = State()
    initial = replace(state)
    stack: list[State] = []
    script, dual_blocks = extract_dual_blocks(script)
    segments: list[Segment] = []
    pieces = TAG_RE.split(script)

    for index, piece in enumerate(pieces):
        if index % 2 == 0:
            add_text_segments(piece, state, segments)
            continue

        tag = piece.strip()
        options = list(parse_commands(tag))
        if not options:
            continue

        # Tags that create a complete segment are interpreted as one command plus options.
        first_key, first_value = options[0]
        option_map = {key: value for key, value in options[1:]}
        if first_value is not None:
            option_map[first_key] = first_value

        if first_key == "dualref":
            opts_text, body = dual_blocks[int(first_value or "-1")]
            dual_opts = commands_dict(opts_text)
            lanes: dict[str, Lane] = {}
            for lane_match in LANE_RE.finditer(body):
                side = lane_match.group("side").lower()
                if side in lanes:
                    raise ValueError(f"dual-blok bevat tweemaal [[{side}]]")
                lanes[side] = parse_lane(side, lane_match.group("opts"), lane_match.group("body"), state)
            if "left" not in lanes or "right" not in lanes:
                raise ValueError("dual-blok heeft zowel [[left ...]] als [[right ...]] nodig")
            segments.append(Dual("dual", lanes["left"], lanes["right"], str(dual_opts.get("label") or "")))
            continue

        if first_key in {"binaural_bed", "binbed", "bed"}:
            carrier = float(clamp(parse_number(option_map.get("carrier") or "180", "carrier"), 40, 1000, "carrier"))
            beat = float(clamp(parse_number(option_map.get("beat") or option_map.get("difference") or "6", "beat"), 0.1, 80, "beat"))
            left_frequency = float(option_map.get("left") or (carrier - beat / 2))
            right_frequency = float(option_map.get("right") or (carrier + beat / 2))
            left_frequency = clamp(left_frequency, 20, 18_000, "left frequency")
            right_frequency = clamp(right_frequency, 20, 18_000, "right frequency")
            gain = parse_db(option_map.get("gain") or option_map.get("volume") or "-38", "binaural bed gain", -12.0)
            fade = int(clamp(parse_duration(option_map.get("fade") or "4s"), 0, 60_000, "fade"))
            segments.append(BinauralBed("binaural_bed", left_frequency, right_frequency, gain, fade))
            continue

        if first_key in {"binaural", "beat"}:
            carrier = float(clamp(parse_number(option_map.get("carrier") or "180", "carrier"), 40, 1000, "carrier"))
            beat = float(clamp(parse_number(option_map.get("beat") or option_map.get("difference") or "6", "beat"), 0.1, 80, "beat"))
            left_frequency = float(option_map.get("left") or (carrier - beat / 2))
            right_frequency = float(option_map.get("right") or (carrier + beat / 2))
            left_frequency = clamp(left_frequency, 20, 18_000, "left frequency")
            right_frequency = clamp(right_frequency, 20, 18_000, "right frequency")
            duration = parse_duration(option_map.get("duration") or "60s")
            gain = parse_db(option_map.get("gain") or option_map.get("volume") or "-32", "binaural gain", -6.0)
            fade = int(clamp(parse_duration(option_map.get("fade") or "3s"), 0, duration // 2, "fade"))
            segments.append(Binaural("binaural", left_frequency, right_frequency, duration, gain, fade))
            continue

        if first_key == "tone" and (first_value is None or any(k in option_map for k in {"side", "freq", "frequency", "duration", "gain", "volume", "fade"})):
            side = parse_side(option_map.get("side") or "both")
            frequency = float(clamp(parse_number(option_map.get("freq") or option_map.get("frequency") or "440", "frequency"), 20, 18_000, "frequency"))
            duration = parse_duration(option_map.get("duration") or "1s")
            gain = parse_db(option_map.get("gain") or option_map.get("volume") or "-24", "tone gain", -6.0)
            fade = int(clamp(parse_duration(option_map.get("fade") or "20ms"), 0, duration // 2, "fade"))
            segments.append(Tone("tone", side, frequency, duration, gain, fade))
            continue

        if first_key == "noise":
            side = parse_side(option_map.get("side") or "both")
            color = str(option_map.get("color") or "pink").lower()
            if color not in NOISE_COLORS:
                raise ValueError("noise color moet een van deze zijn: " + ", ".join(sorted(NOISE_COLORS)))
            duration = parse_duration(option_map.get("duration") or "1s")
            gain = parse_db(option_map.get("gain") or option_map.get("volume") or "-32", "noise gain", -12.0)
            fade = int(clamp(parse_duration(option_map.get("fade") or "50ms"), 0, duration // 2, "fade"))
            segments.append(Noise("noise", side, color, duration, gain, fade))
            continue

        if first_key == "sound":
            file = str(option_map.get("file") or first_value or "").strip()
            if not file:
                raise ValueError("sound heeft file=... nodig")
            side = parse_side(option_map.get("side") or "both")
            gain = parse_db(option_map.get("gain") or option_map.get("volume") or "-12", "sound gain")
            delay = int(clamp(parse_duration(option_map.get("delay"), "delay") if option_map.get("delay") else 0, 0, 60_000, "delay"))
            duration = parse_duration(option_map.get("duration"), "duration") if option_map.get("duration") else None
            fade = int(clamp(parse_duration(option_map.get("fade") or "20ms"), 0, 10_000, "fade"))
            segments.append(Sound("sound", side, file, gain, delay, duration, fade))
            continue

        for key, value in options:
            if key in {"pause", "silence", "hold", "p"}:
                segments.append(Pause("pause", int(clamp(parse_duration(value, "pause"), 0, 600_000, "pause"))))
            elif key in {"actor", "person", "character"}:
                if not value:
                    raise ValueError("actor heeft een naam nodig")
                alias = value.lower()
                state.actor = alias
                state.voice = ACTORS.get(alias, value)
            elif key == "voice":
                if not value:
                    raise ValueError("voice heeft een stem-ID nodig")
                state.actor = "custom"
                state.voice = value
            elif key in {"mood", "tone", "emotion"}:
                if not value:
                    raise ValueError("mood heeft een naam nodig")
                state = apply_mood(state, value)  # type: ignore[assignment]
            elif key in MOODS and value is None:
                state = apply_mood(state, key)  # type: ignore[assignment]
            elif key in {"tension", "spanning"}:
                level = int(clamp(parse_int(value, "tension"), 1, 3, "tension"))
                state = apply_mood(state, f"tension{level}")  # type: ignore[assignment]
            elif key == "rate":
                state.rate = int(clamp(parse_int(value, "rate"), -80, 200, "rate"))
            elif key == "pitch":
                state.pitch = int(clamp(parse_int(value, "pitch"), -100, 100, "pitch"))
            elif key in {"volume", "tts_volume", "ttsvolume"}:
                state.tts_volume = int(clamp(parse_int(value, "tts_volume"), -80, 0, "tts_volume"))
            elif key == "fx":
                if not value or value.lower() not in FX_FILTERS:
                    raise ValueError("fx moet een van deze zijn: " + ", ".join(sorted(FX_FILTERS)))
                state.fx = value.lower()
            elif key in {"paragraph", "alinea"}:
                state.paragraph = int(clamp(parse_duration(value, "paragraph"), 0, 60_000, "paragraph"))
            elif key in {"left", "left_gain", "leftvolume", "left_volume"}:
                state.left_gain = parse_db(value, "left gain")
            elif key in {"right", "right_gain", "rightvolume", "right_volume"}:
                state.right_gain = parse_db(value, "right gain")
            elif key in {"left_delay", "ldelay"}:
                state.left_delay = int(clamp(parse_duration(value, "left delay"), 0, 5000, "left delay"))
            elif key in {"right_delay", "rdelay"}:
                state.right_delay = int(clamp(parse_duration(value, "right delay"), 0, 5000, "right delay"))
            elif key in {"ear", "side"}:
                side = parse_side(value)
                if side == "left":
                    state.left_gain, state.right_gain = 0.0, SILENCE_DB
                elif side == "right":
                    state.left_gain, state.right_gain = SILENCE_DB, 0.0
                else:
                    state.left_gain, state.right_gain = 0.0, 0.0
            elif key == "pan":
                state.left_gain, state.right_gain = pan_to_gains(parse_number(value, "pan"))
            elif key in {"center", "centre", "both"} and value is None:
                state.left_gain, state.right_gain = 0.0, 0.0
            elif key in {"left_only", "linksonly", "links"} and value is None:
                state.left_gain, state.right_gain = 0.0, SILENCE_DB
            elif key in {"right_only", "rechtsonly", "rechts"} and value is None:
                state.left_gain, state.right_gain = SILENCE_DB, 0.0
            elif key == "swap" and value is None:
                state.left_gain, state.right_gain = state.right_gain, state.left_gain
                state.left_delay, state.right_delay = state.right_delay, state.left_delay
            elif key == "push":
                stack.append(replace(state))
            elif key == "pop":
                if not stack:
                    raise ValueError("[[pop]] gebruikt zonder eerdere [[push]]")
                state = stack.pop()
            elif key == "reset":
                state = replace(initial)
                stack.clear()
            elif key in {"mark", "label"}:
                pass
            else:
                raise ValueError(f"onbekend commando in [[{tag}]]: {key}")

    return segments


def cache_key(text: str, voice: VoiceState) -> str:
    payload = {"version": CODE_VERSION, "text": text, "voice": asdict(voice)}
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run(command: list[str]) -> None:
    result = subprocess.run(command, check=False)
    if result.returncode:
        raise RuntimeError("opdracht mislukte: " + " ".join(shlex.quote(part) for part in command))


def ffprobe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        check=False, capture_output=True, text=True,
    )
    if result.returncode:
        raise RuntimeError(f"kon duur niet lezen: {path}")
    return float(result.stdout.strip())


def create_stereo_silence(path: Path, milliseconds: int) -> None:
    frames = round(SAMPLE_RATE * milliseconds / 1000)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"\x00\x00\x00\x00" * frames)


def db_filter(db: float) -> str:
    return "0" if db <= -79.9 else f"{db:.3f}dB"


def fade_filter(duration_ms: int, fade_ms: int) -> str:
    if fade_ms <= 0:
        return "anull"
    duration = duration_ms / 1000.0
    fade = min(fade_ms / 1000.0, duration / 2.0)
    return f"afade=t=in:st=0:d={fade:.6f},afade=t=out:st={max(0.0, duration-fade):.6f}:d={fade:.6f}"


async def render_voice_mono(text: str, voice: VoiceState, cache_dir: Path, work_dir: Path) -> Path:
    key = cache_key(text, voice)
    cached = cache_dir / f"{key}.wav"
    if cached.exists() and cached.stat().st_size > 1000:
        return cached

    mp3 = work_dir / f"{key}.mp3"
    temporary_wav = work_dir / f"{key}.wav"
    communicate = edge_tts.Communicate(
        text,
        voice.voice,
        rate=signed_percent(voice.rate),
        volume=signed_percent(voice.tts_volume),
        pitch=signed_hz(voice.pitch),
    )
    await communicate.save(str(mp3))
    filters = FX_FILTERS[voice.fx] + ",afade=t=in:st=0:d=0.015,alimiter=limit=0.88:attack=5:release=60"
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(mp3), "-af", filters,
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(temporary_wav),
    ])
    temporary_wav.replace(cached)
    return cached


def stereo_from_mono(mono: Path, output: Path, left_gain: float, right_gain: float, left_delay: int, right_delay: int) -> None:
    graph = (
        "[0:a]aformat=sample_fmts=fltp:channel_layouts=mono,asplit=2[l0][r0];"
        f"[l0]volume={db_filter(left_gain)},adelay={left_delay}[l];"
        f"[r0]volume={db_filter(right_gain)},adelay={right_delay}[r];"
        "[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,"
        "alimiter=limit=0.90:attack=5:release=60[out]"
    )
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mono),
        "-filter_complex", graph, "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2",
        "-c:a", "pcm_s16le", str(output),
    ])


def generate_tone_mono(path: Path, frequency: float, duration_ms: int, fade_ms: int) -> None:
    duration = duration_ms / 1000.0
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=frequency={frequency:.6f}:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-af", fade_filter(duration_ms, fade_ms), "-ac", "1", "-c:a", "pcm_s16le", str(path),
    ])


def generate_noise_mono(path: Path, color: str, duration_ms: int, fade_ms: int) -> None:
    duration = duration_ms / 1000.0
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", f"anoisesrc=color={color}:amplitude=0.25:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-af", fade_filter(duration_ms, fade_ms), "-ac", "1", "-c:a", "pcm_s16le", str(path),
    ])


def convert_sound_mono(source: Path, output: Path, duration_ms: int | None, fade_ms: int) -> None:
    if not source.exists():
        raise FileNotFoundError(f"geluidsbestand niet gevonden: {source}")
    command = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(source)]
    filters: list[str] = []
    if duration_ms:
        filters.append(f"atrim=duration={duration_ms/1000.0:.6f}")
        filters.append(fade_filter(duration_ms, fade_ms))
    elif fade_ms:
        filters.append(f"afade=t=in:st=0:d={fade_ms/1000.0:.6f}")
    if filters:
        command += ["-af", ",".join(filters)]
    command += ["-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(output)]
    run(command)


def render_binaural(segment: Binaural, output: Path) -> None:
    duration = segment.duration_ms / 1000.0
    fade = fade_filter(segment.duration_ms, segment.fade_ms)
    graph = (
        f"[0:a]{fade},volume={db_filter(segment.gain)}[l];"
        f"[1:a]{fade},volume={db_filter(segment.gain)}[r];"
        "[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,"
        "alimiter=limit=0.88:attack=5:release=60[out]"
    )
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=frequency={segment.left_frequency:.6f}:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-f", "lavfi", "-i", f"sine=frequency={segment.right_frequency:.6f}:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-filter_complex", graph, "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2",
        "-c:a", "pcm_s16le", str(output),
    ])


def mix_binaural_bed(session_wav: Path, output: Path, bed: BinauralBed) -> None:
    duration = ffprobe_duration(session_wav)
    duration_ms = max(1, int(round(duration * 1000)))
    fade = min(bed.fade_ms, duration_ms // 2)
    tone_fade = fade_filter(duration_ms, fade)
    graph = (
        f"[1:a]{tone_fade},volume={db_filter(bed.gain)}[bl];"
        f"[2:a]{tone_fade},volume={db_filter(bed.gain)}[br];"
        "[bl][br]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR[bst];"
        "[0:a][bst]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.90:attack=5:release=60[out]"
    )
    common = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(session_wav),
        "-f", "lavfi", "-i", f"sine=frequency={bed.left_frequency:.6f}:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-f", "lavfi", "-i", f"sine=frequency={bed.right_frequency:.6f}:sample_rate={SAMPLE_RATE}:duration={duration:.6f}",
        "-filter_complex", graph, "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2",
    ]
    suffix = output.suffix.lower()
    if suffix == ".wav":
        command = common + ["-c:a", "pcm_s16le", str(output)]
    elif suffix in {".m4a", ".mp4", ".aac"}:
        command = common + ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(output)]
    elif suffix == ".mp3":
        command = common + ["-c:a", "libmp3lame", "-b:a", "160k", str(output)]
    else:
        raise ValueError("uitvoer moet eindigen op .m4a, .wav, .aac, .mp4 of .mp3")
    run(command)


async def render_lane_mono(lane: Lane, cache_dir: Path, work_dir: Path, name: str) -> Path:
    if lane.source_type == "speech":
        return await render_voice_mono(lane.text, lane.voice, cache_dir, work_dir)
    output = work_dir / f"lane-{name}.wav"
    if lane.source_type == "tone":
        generate_tone_mono(output, lane.frequency or 440.0, lane.duration_ms or 1000, lane.fade_ms)
    elif lane.source_type == "noise":
        generate_noise_mono(output, lane.color or "pink", lane.duration_ms or 1000, lane.fade_ms)
    else:
        convert_sound_mono(Path(lane.file or "").expanduser(), output, lane.duration_ms, lane.fade_ms)
    return output


async def render_dual(segment: Dual, output: Path, cache_dir: Path, work_dir: Path, number: int) -> None:
    left_mono = await render_lane_mono(segment.left, cache_dir, work_dir, f"{number}-left")
    right_mono = await render_lane_mono(segment.right, cache_dir, work_dir, f"{number}-right")
    left_duration = ffprobe_duration(left_mono) + segment.left.delay_ms / 1000.0
    right_duration = ffprobe_duration(right_mono) + segment.right.delay_ms / 1000.0
    total = max(left_duration, right_duration)
    graph = (
        f"[0:a]aformat=sample_fmts=fltp:channel_layouts=mono,volume={db_filter(segment.left.gain)},"
        f"adelay={segment.left.delay_ms},apad=whole_dur={total:.6f},atrim=duration={total:.6f}[l];"
        f"[1:a]aformat=sample_fmts=fltp:channel_layouts=mono,volume={db_filter(segment.right.gain)},"
        f"adelay={segment.right.delay_ms},apad=whole_dur={total:.6f},atrim=duration={total:.6f}[r];"
        "[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,"
        "alimiter=limit=0.90:attack=5:release=60[out]"
    )
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(left_mono), "-i", str(right_mono),
        "-filter_complex", graph, "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2",
        "-c:a", "pcm_s16le", str(output),
    ])


def quote_concat(path: Path) -> str:
    return "file '" + str(path).replace("'", "'\\''") + "'"


def concat_audio(parts: list[Path], output: Path, work_dir: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    concat_file = work_dir / "concat.txt"
    concat_file.write_text("\n".join(quote_concat(part) for part in parts) + "\n", encoding="utf-8")
    common = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-af", "alimiter=limit=0.90:attack=5:release=60",
    ]
    suffix = output.suffix.lower()
    if suffix == ".wav":
        command = common + ["-c:a", "pcm_s16le", str(output)]
    elif suffix in {".m4a", ".mp4", ".aac"}:
        command = common + ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(output)]
    elif suffix == ".mp3":
        command = common + ["-c:a", "libmp3lame", "-b:a", "160k", str(output)]
    else:
        raise ValueError("uitvoer moet eindigen op .m4a, .wav, .aac, .mp4 of .mp3")
    run(command)


def describe_lane(lane: Lane) -> str:
    if lane.source_type == "speech":
        source = f"speech {lane.voice.actor}/{lane.voice.mood}: {lane.text}"
    elif lane.source_type == "tone":
        source = f"tone {lane.frequency:g} Hz, {lane.duration_ms} ms"
    elif lane.source_type == "noise":
        source = f"{lane.color} noise, {lane.duration_ms} ms"
    else:
        source = f"sound {lane.file}"
    return f"{source}; gain={lane.gain:+g} dB delay={lane.delay_ms} ms"


def print_preview(segments: list[Segment]) -> None:
    for number, segment in enumerate(segments, 1):
        if isinstance(segment, Pause):
            print(f"{number:03}: [stereo stilte {segment.milliseconds} ms]")
        elif isinstance(segment, Speech):
            s = segment.state
            print(
                f"{number:03}: [speech {s.actor}/{s.mood}; L={s.left_gain:+g} dB/{s.left_delay} ms; "
                f"R={s.right_gain:+g} dB/{s.right_delay} ms]\n     {segment.text}"
            )
        elif isinstance(segment, Binaural):
            print(
                f"{number:03}: [binaural L={segment.left_frequency:g} Hz R={segment.right_frequency:g} Hz "
                f"verschil={abs(segment.right_frequency-segment.left_frequency):g} Hz, {segment.duration_ms} ms, {segment.gain:+g} dB]"
            )
        elif isinstance(segment, BinauralBed):
            print(
                f"{number:03}: [BINAURAL BED hele sessie: L={segment.left_frequency:g} Hz "
                f"R={segment.right_frequency:g} Hz verschil={abs(segment.right_frequency-segment.left_frequency):g} Hz, "
                f"{segment.gain:+g} dB]"
            )
        elif isinstance(segment, Tone):
            print(f"{number:03}: [tone {segment.side} {segment.frequency:g} Hz, {segment.duration_ms} ms, {segment.gain:+g} dB]")
        elif isinstance(segment, Noise):
            print(f"{number:03}: [noise {segment.side} {segment.color}, {segment.duration_ms} ms, {segment.gain:+g} dB]")
        elif isinstance(segment, Sound):
            print(f"{number:03}: [sound {segment.side} {segment.file}, gain={segment.gain:+g} dB delay={segment.delay_ms} ms]")
        else:
            label = f" {segment.label}" if segment.label else ""
            print(f"{number:03}: [DUAL{label}]\n     LEFT : {describe_lane(segment.left)}\n     RIGHT: {describe_lane(segment.right)}")


async def show_voices() -> None:
    voices = await edge_tts.list_voices()
    dutch = [voice for voice in voices if voice.get("Locale") == "nl-NL"]
    for voice in dutch:
        personality = ", ".join(voice.get("VoiceTag", {}).get("VoicePersonalities", []))
        print(f"{voice.get('ShortName', '?'):32} {voice.get('Gender', '?'):8} {personality}")


async def async_main(arguments: argparse.Namespace) -> int:
    if arguments.voices:
        if edge_tts is None:
            print("edge-tts ontbreekt. Voer het installatieblok opnieuw uit.", file=sys.stderr)
            return 2
        await show_voices()
        return 0
    if arguments.actors:
        for alias, voice in ACTORS.items():
            print(f"{alias:12} -> {voice}")
        return 0
    if arguments.moods:
        for name, settings in MOODS.items():
            print(f"{name:12} {settings}")
        return 0

    cache_dir = Path.home() / ".cache" / "hypnotts3"
    if arguments.clear_cache:
        shutil.rmtree(cache_dir, ignore_errors=True)
        print("HypnoTTS 3-cache is gewist.")
        return 0

    source = Path(arguments.file or (Path.home() / "hypnotts" / "sessie3.hyp")).expanduser()
    if not source.exists():
        raise FileNotFoundError(f"bestand niet gevonden: {source}")
    segments = parse_script(source.read_text(encoding="utf-8"))
    if not segments:
        raise ValueError("de sessie bevat geen audio-onderdelen")
    if arguments.preview:
        print_preview(segments)
        return 0

    beds = [segment for segment in segments if isinstance(segment, BinauralBed)]
    if len(beds) > 1:
        raise ValueError("gebruik maximaal één [[binaural_bed ...]] per sessie")
    bed = beds[0] if beds else None
    audio_segments = [segment for segment in segments if not isinstance(segment, BinauralBed)]
    if not audio_segments:
        raise ValueError("een binaural bed heeft ook gesproken tekst, pauzes of andere audio nodig")

    needs_tts = any(
        isinstance(segment, Speech)
        or (isinstance(segment, Dual) and (segment.left.source_type == "speech" or segment.right.source_type == "speech"))
        for segment in audio_segments
    )
    if needs_tts and edge_tts is None:
        print("edge-tts ontbreekt. Voer het installatieblok opnieuw uit.", file=sys.stderr)
        return 2
    required_programs = ["ffmpeg", "ffprobe"] + ([] if arguments.no_play else ["mpv"])
    for program in required_programs:
        if not shutil.which(program):
            raise RuntimeError(f"{program} ontbreekt; voer het installatieblok opnieuw uit")

    output = Path(arguments.output or (Path.home() / "hypnotts" / "sessie3.m4a")).expanduser()
    cache_dir.mkdir(parents=True, exist_ok=True)
    print(f"Regie bevat {len(audio_segments)} audio-onderdelen. Stereo- en dichotische audio wordt opgebouwd…")

    parts: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="hypnotts3-") as temporary:
        work_dir = Path(temporary)
        for index, segment in enumerate(audio_segments):
            part = work_dir / f"part-{index:04}.wav"
            if isinstance(segment, Pause):
                create_stereo_silence(part, segment.milliseconds)
            elif isinstance(segment, Speech):
                mono = await render_voice_mono(segment.text, copy_voice(segment.state), cache_dir, work_dir)
                stereo_from_mono(
                    mono, part, segment.state.left_gain, segment.state.right_gain,
                    segment.state.left_delay, segment.state.right_delay,
                )
            elif isinstance(segment, Binaural):
                render_binaural(segment, part)
            elif isinstance(segment, Tone):
                mono = work_dir / f"tone-{index:04}.wav"
                generate_tone_mono(mono, segment.frequency, segment.duration_ms, segment.fade_ms)
                left_gain = segment.gain if segment.side in {"left", "both"} else SILENCE_DB
                right_gain = segment.gain if segment.side in {"right", "both"} else SILENCE_DB
                stereo_from_mono(mono, part, left_gain, right_gain, 0, 0)
            elif isinstance(segment, Noise):
                mono = work_dir / f"noise-{index:04}.wav"
                generate_noise_mono(mono, segment.color, segment.duration_ms, segment.fade_ms)
                left_gain = segment.gain if segment.side in {"left", "both"} else SILENCE_DB
                right_gain = segment.gain if segment.side in {"right", "both"} else SILENCE_DB
                stereo_from_mono(mono, part, left_gain, right_gain, 0, 0)
            elif isinstance(segment, Sound):
                mono = work_dir / f"sound-{index:04}.wav"
                convert_sound_mono(Path(segment.file).expanduser(), mono, segment.duration_ms, segment.fade_ms)
                left_gain = segment.gain if segment.side in {"left", "both"} else SILENCE_DB
                right_gain = segment.gain if segment.side in {"right", "both"} else SILENCE_DB
                stereo_from_mono(mono, part, left_gain, right_gain, segment.delay_ms, segment.delay_ms)
            else:
                await render_dual(segment, part, cache_dir, work_dir, index)
            parts.append(part)
            print(f"  {index+1:03}/{len(audio_segments):03} {segment.kind}")

        if bed is None:
            concat_audio(parts, output, work_dir)
        else:
            dry_session = work_dir / "session-without-bed.wav"
            concat_audio(parts, dry_session, work_dir)
            mix_binaural_bed(dry_session, output, bed)

    print(f"Klaar: {output}")
    if not arguments.no_play:
        run(["mpv", "--no-video", "--really-quiet", str(output)])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="HypnoTTS 3: neurale stemmen, per-oorregie, dichotische audio en binaurale tonen")
    parser.add_argument("file", nargs="?", help=".hyp-bestand; standaard ~/hypnotts/sessie3.hyp")
    parser.add_argument("-o", "--output", help="uitvoerbestand; standaard ~/hypnotts/sessie3.m4a")
    parser.add_argument("--no-play", action="store_true", help="alleen renderen, niet afspelen")
    parser.add_argument("--preview", action="store_true", help="toon de regie zonder audio te maken")
    parser.add_argument("--voices", action="store_true", help="toon beschikbare Nederlandse online stemmen")
    parser.add_argument("--actors", action="store_true", help="toon ingebouwde stempersonages")
    parser.add_argument("--moods", action="store_true", help="toon ingebouwde stemmingen")
    parser.add_argument("--clear-cache", action="store_true", help="wis eerder gemaakte stemfragmenten")
    return asyncio.run(async_main(parser.parse_args()))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nHypnoTTS 3 is gestopt.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as error:
        print(f"Fout: {error}", file=sys.stderr)
        raise SystemExit(1)
