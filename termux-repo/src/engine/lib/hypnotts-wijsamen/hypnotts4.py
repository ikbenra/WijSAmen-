#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

VERSION = "4.0.1"

REPEAT_RE = re.compile(r"\[\[repeat(?P<opts>[^\]]*)\]\](?P<body>.*?)\[\[/repeat\]\]", re.I | re.S)
LAYER_RE = re.compile(r"\[\[layer(?P<opts>[^\]]*)\]\](?P<body>.*?)\[\[/layer\]\]", re.I | re.S)
ROUTE_RE = re.compile(r"\[\[route(?P<opts>[^\]]*)\]\](?P<body>.*?)\[\[/route\]\]", re.I | re.S)
BRIDGE_RE = re.compile(r"\[\[bridge(?P<opts>[^\]]*)\]\](?P<body>.*?)\[\[/bridge\]\]", re.I | re.S)

SELF_TAG_RE = re.compile(
    r"\[\[(?P<name>proof|ifthen|transfer|chain|probe|meta|node|link)(?P<opts>[^\]]*)\]\]",
    re.I
)

COMMENT_RE = re.compile(r"(?m)^\s*#.*(?:\n|$)")
LOW_TAG_RE = re.compile(r"\[\[(.*?)\]\]", re.S)

@dataclass
class MetaEvent:
    kind: str
    data: dict[str, Any]

class CompileError(ValueError):
    pass

def parse_opts(text: str) -> dict[str, str | None]:
    """Parse key=value options while preserving punctuation inside quoted values."""
    result: dict[str, str | None] = {}
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.whitespace += ","
    for token in lexer:
        if "=" in token:
            k, v = token.split("=", 1)
            result[k.strip().lower()] = v.strip()
        else:
            result[token.strip().lower()] = None
    return result

def duration_text(value: str | None, default: str) -> str:
    return value or default

def actor_tag(opts: dict[str, str | None], default_actor="fenna", default_mood="focus") -> str:
    actor = opts.get("actor") or default_actor
    mood = opts.get("mood") or default_mood
    extras = []
    for key in ("rate", "pitch", "paragraph"):
        if opts.get(key) is not None:
            extras.append(f"{key}={opts[key]}")
    suffix = (" " + " ".join(extras)) if extras else ""
    return f"[[actor={actor} mood={mood}{suffix}]]"

def clean_text(value: str | None) -> str:
    return (value or "").replace("\\n", "\n").strip()

def expand_repeat(script: str) -> str:
    while True:
        m = REPEAT_RE.search(script)
        if not m:
            break
        opts = parse_opts(m.group("opts"))
        body = m.group("body").strip()
        times = int(opts.get("times") or opts.get("n") or "2")
        if not 1 <= times <= 12:
            raise CompileError("repeat times moet tussen 1 en 12 liggen")
        gap = duration_text(opts.get("gap"), "600ms")
        items = []
        for i in range(times):
            items.append(body)
            if i < times - 1:
                items.append(f"[[pause={gap}]]")
        script = script[:m.start()] + "\n".join(items) + script[m.end():]
    return script

def parse_route_opts(text: str) -> dict[str, str | None]:
    return parse_opts(text)

def lane_header(side: str, opts: dict[str, str | None]) -> str:
    actor = opts.get("actor") or ("fenna" if side == "left" else "colette")
    mood = opts.get("mood") or ("focus" if side == "left" else "soft")
    gain = opts.get("gain") or "-11"
    delay = opts.get("delay") or ("1ms" if side == "left" else "90ms")
    # HypnoTTS3 accepts delays from 1 ms upward. Older HypnoTTS4 used
    # 0 ms on the left lane, which could make a valid dual layer fail
    # during the final HypnoTTS3 parse.
    if re.fullmatch(r"0+(?:\.0+)?ms", str(delay).strip(), re.I):
        delay = "1ms"
    return f"[[{side} actor={actor} mood={mood} gain={gain} delay={delay}]]"

def expand_layers(script: str, meta: list[MetaEvent]) -> str:
    while True:
        m = LAYER_RE.search(script)
        if not m:
            break
        opts = parse_opts(m.group("opts"))
        label = opts.get("label") or f"layer-{len([x for x in meta if x.kind=='layer'])+1}"
        mode = (opts.get("mode") or "sequential").lower()
        gap = opts.get("gap") or "700ms"
        body = m.group("body")
        routes = [(parse_route_opts(r.group("opts")), r.group("body").strip()) for r in ROUTE_RE.finditer(body)]
        bridge_m = BRIDGE_RE.search(body)
        bridge = None
        if bridge_m:
            bridge = (parse_opts(bridge_m.group("opts")), bridge_m.group("body").strip())

        if len(routes) < 2:
            raise CompileError(f"layer '{label}' heeft minimaal twee [[route]] blokken nodig")

        meta.append(MetaEvent("layer", {
            "label": label, "mode": mode,
            "routes": [r[0].get("name") or f"route{i+1}" for i, r in enumerate(routes)],
            "has_bridge": bridge is not None,
        }))

        out: list[str] = []
        if mode in {"dual", "parallel", "dichotic"}:
            if len(routes) != 2:
                raise CompileError(f"layer '{label}' in dual mode heeft precies twee routes nodig")
            out.append(f'[[dual label="{label}"]]')
            out.append(lane_header("left", routes[0][0]))
            out.append(routes[0][1])
            out.append(lane_header("right", routes[1][0]))
            out.append(routes[1][1])
            out.append("[[/dual]]")
        elif mode in {"weave", "gevlochten"}:
            # A -> B -> A -> B gives repetition without forcing simultaneity.
            for idx in (0, 1, 0, 1):
                ropts, rtext = routes[idx]
                out.append(actor_tag(ropts, "fenna" if idx == 0 else "colette", "focus" if idx == 0 else "soft"))
                out.append(rtext)
                out.append(f"[[pause={gap}]]")
        else:
            for i, (ropts, rtext) in enumerate(routes):
                out.append(actor_tag(ropts, "fenna" if i % 2 == 0 else "colette", "focus" if i % 2 == 0 else "soft"))
                out.append(rtext)
                if i < len(routes)-1:
                    out.append(f"[[pause={gap}]]")

        if bridge:
            bopts, btext = bridge
            out.append(f"[[pause={gap}]]")
            out.append("[[center]]")
            out.append(actor_tag(bopts, "colette", "loving"))
            out.append(btext)

        script = script[:m.start()] + "\n".join(out) + script[m.end():]
    return script

def expand_self_tags(script: str, meta: list[MetaEvent]) -> str:
    def repl(m: re.Match[str]) -> str:
        name = m.group("name").lower()
        opts = parse_opts(m.group("opts"))

        if name in {"meta", "node", "link"}:
            meta.append(MetaEvent(name, dict(opts)))
            return ""

        if name == "proof":
            fact = clean_text(opts.get("fact"))
            result = clean_text(opts.get("result") or opts.get("effect"))
            bridge = clean_text(opts.get("bridge") or opts.get("link"))
            test = clean_text(opts.get("test"))
            if not fact or not result:
                raise CompileError("proof heeft fact= en result= nodig")
            meta.append(MetaEvent("proof", {
                "label": opts.get("label") or "",
                "fact": fact, "result": result,
                "bridge": bridge, "test": test,
            }))
            pause = duration_text(opts.get("pause"), "650ms")
            actor = actor_tag(opts, "fenna", "focus")
            chunks = [actor, fact, f"[[pause={pause}]]", result]
            if bridge:
                chunks += [f"[[pause={pause}]]", bridge]
            if test:
                chunks += [f"[[pause={pause}]]", test]
            return "\n".join(chunks)

        if name == "ifthen":
            cue = clean_text(opts.get("cue"))
            response = clean_text(opts.get("response"))
            bridge = clean_text(opts.get("bridge"))
            if not cue or not response:
                raise CompileError("ifthen heeft cue= en response= nodig")
            meta.append(MetaEvent("ifthen", {
                "label": opts.get("label") or "",
                "cue": cue, "response": response, "bridge": bridge,
            }))
            pause = duration_text(opts.get("pause"), "550ms")
            actor = actor_tag(opts, "fenna", "focus")
            chunks = [actor, cue, f"[[pause={pause}]]", response]
            if bridge:
                chunks += [f"[[pause={pause}]]", bridge]
            return "\n".join(chunks)

        if name == "transfer":
            cue = clean_text(opts.get("cue"))
            context = clean_text(opts.get("context"))
            response = clean_text(opts.get("response"))
            bridge = clean_text(opts.get("bridge"))
            if not context or not response:
                raise CompileError("transfer heeft context= en response= nodig")
            meta.append(MetaEvent("transfer", {
                "label": opts.get("label") or "",
                "cue": cue, "context": context,
                "response": response, "bridge": bridge,
            }))
            pause = duration_text(opts.get("pause"), "600ms")
            actor = actor_tag(opts, "fenna", "awake")
            chunks = [actor]
            if context:
                chunks += [context, f"[[pause={pause}]]"]
            if cue:
                chunks += [cue, f"[[pause={pause}]]"]
            chunks += [response]
            if bridge:
                chunks += [f"[[pause={pause}]]", bridge]
            return "\n".join(chunks)

        if name == "chain":
            raw_steps = opts.get("steps") or ""
            steps = [s.strip() for s in raw_steps.split("|") if s.strip()]
            if len(steps) < 2:
                raise CompileError("chain heeft steps=\"stap1|stap2|...\" nodig")
            repeat = int(opts.get("repeat") or "1")
            if not 1 <= repeat <= 6:
                raise CompileError("chain repeat moet tussen 1 en 6 liggen")
            pause = duration_text(opts.get("pause"), "350ms")
            cycle_gap = duration_text(opts.get("gap"), "800ms")
            meta.append(MetaEvent("chain", {
                "label": opts.get("label") or "", "steps": steps, "repeat": repeat,
            }))
            chunks = [actor_tag(opts, "fenna", "focus")]
            for cycle in range(repeat):
                for i, step in enumerate(steps):
                    chunks.append(step)
                    if i < len(steps)-1:
                        chunks.append(f"[[pause={pause}]]")
                if cycle < repeat-1:
                    chunks.append(f"[[pause={cycle_gap}]]")
            return "\n".join(chunks)

        if name == "probe":
            label = opts.get("label") or ""
            prompt = clean_text(opts.get("prompt") or "Merk wat werkelijk veranderde.")
            pause = duration_text(opts.get("pause"), "5s")
            meta.append(MetaEvent("probe", {
                "label": label, "prompt": prompt, "pause": pause,
                "metric": opts.get("metric") or "",
            }))
            return "\n".join([actor_tag(opts, "colette", "soft"), prompt, f"[[pause={pause}]]"])

        return m.group(0)

    return SELF_TAG_RE.sub(repl, script)

def compile_hypx(text: str) -> tuple[str, list[MetaEvent]]:
    meta: list[MetaEvent] = []
    text = expand_repeat(text)
    text = expand_layers(text, meta)
    text = expand_self_tags(text, meta)
    return text, meta

def spoken_text(compiled: str) -> str:
    text = COMMENT_RE.sub("", compiled)
    text = LOW_TAG_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()

def default_profile() -> dict[str, Any]:
    return {
        "blocked_substrings": ["naar"],
        "warn_words": {
            "krijgt": "Overweeg: verdient / bouwt / levert / wordt beschikbaar.",
            "krijgen": "Overweeg: verdienen / opbouwen / opleveren / beschikbaar worden.",
            "moet": "Overweeg alleen indien functioneel; permissieve of bewijsdragende formulering kan beter passen.",
        },
        "max_negative_markers": 12,
        "negative_markers": [
            "ramp", "hopeloos", "mislukken", "falen", "wantrouwen",
            "respectloos", "ondraaglijk"
        ],
    }

def load_profile(path: str | None) -> dict[str, Any]:
    profile = default_profile()
    if not path:
        default = Path.home() / ".config" / "hypnotts4" / "profile.json"
        if default.exists():
            path = str(default)
    if path:
        user = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
        profile.update(user)
    return profile

def lint(compiled: str, profile: dict[str, Any]) -> tuple[list[str], list[str]]:
    spoken = spoken_text(compiled)
    errors: list[str] = []
    warnings: list[str] = []

    for token in profile.get("blocked_substrings", []):
        if token and re.search(re.escape(token), spoken, re.I):
            errors.append(f"Geblokkeerde associatie gevonden: {token!r}")

    for word, advice in profile.get("warn_words", {}).items():
        count = len(re.findall(rf"\b{re.escape(word)}\b", spoken, re.I))
        if count:
            warnings.append(f"{word!r}: {count}x. {advice}")

    negs = []
    for word in profile.get("negative_markers", []):
        c = len(re.findall(rf"\b{re.escape(word)}\b", spoken, re.I))
        if c:
            negs.append((word, c))
    total = sum(c for _, c in negs)
    max_neg = int(profile.get("max_negative_markers", 12))
    if total > max_neg:
        warnings.append(f"Veel probleemgerichte markers: {total} > {max_neg}: {negs}")
    return errors, warnings

def architecture(meta: list[MetaEvent]) -> dict[str, Any]:
    nodes: dict[str, dict[str, Any]] = {}
    links: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for event in meta:
        counts[event.kind] = counts.get(event.kind, 0) + 1
        if event.kind == "node":
            node_id = str(event.data.get("id") or event.data.get("name") or "").strip()
            if node_id:
                nodes[node_id] = dict(event.data)
        elif event.kind == "link":
            links.append(dict(event.data))

    indeg = {k: 0 for k in nodes}
    outdeg = {k: 0 for k in nodes}
    bad_links = []
    for link in links:
        a = str(link.get("from") or "").strip()
        b = str(link.get("to") or "").strip()
        if a not in nodes or b not in nodes:
            bad_links.append(link)
            continue
        outdeg[a] += 1
        indeg[b] += 1

    isolated = [k for k in nodes if indeg[k] == 0 and outdeg[k] == 0]
    convergences = [k for k in nodes if indeg[k] >= 2]
    forks = [k for k in nodes if outdeg[k] >= 2]

    checks = {
        "evidence_loop": counts.get("proof", 0) > 0,
        "cue_response": (counts.get("ifthen", 0) + counts.get("transfer", 0)) > 0,
        "microtest": counts.get("probe", 0) > 0,
        "multi_route": counts.get("layer", 0) > 0,
        "response_chain": counts.get("chain", 0) > 0,
        "context_transfer": counts.get("transfer", 0) > 0,
        "network_links": len(links) > 0 if nodes else True,
    }

    return {
        "version": VERSION,
        "counts": counts,
        "nodes": len(nodes),
        "links": len(links),
        "isolated_nodes": isolated,
        "convergence_nodes": convergences,
        "fork_nodes": forks,
        "invalid_links": bad_links,
        "design_checks": checks,
    }

def print_architecture(report: dict[str, Any]) -> None:
    print("HypnoTTS4 architectuur")
    print(json.dumps(report, indent=2, ensure_ascii=False))

def find_hypnotts3() -> list[str]:
    import shutil
    exe = shutil.which("hypnotts3")
    if exe:
        return [exe]
    candidate = Path.home() / "hypnotts" / "hypnotts3.py"
    if candidate.exists():
        return [sys.executable, str(candidate)]
    raise FileNotFoundError("hypnotts3 niet gevonden in PATH en niet in ~/hypnotts/hypnotts3.py")

def write_sidecar(meta: list[MetaEvent], source: Path, compiled: Path) -> Path:
    sidecar = compiled.with_suffix(compiled.suffix + ".meta.json")
    payload = {
        "hypnotts4_version": VERSION,
        "source": str(source),
        "compiled": str(compiled),
        "events": [asdict(e) for e in meta],
        "architecture": architecture(meta),
    }
    sidecar.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return sidecar

def interactive_log(source: Path, meta: list[MetaEvent]) -> None:
    print("\nOptionele responslog (Enter = overslaan).")
    fields = {}
    for key, label in [
        ("comfort", "Comfort 0-10"),
        ("absorption", "Absorptie 0-10"),
        ("automaticity", "Vanzelf/automatisch gevoel 0-10"),
        ("clarity", "Helderheid na afloop 0-10"),
        ("target", "Doeleffect 0-10"),
    ]:
        value = input(f"{label}: ").strip()
        if value:
            try:
                fields[key] = max(0, min(10, int(value)))
            except ValueError:
                fields[key] = value
    note = input("Korte notitie: ").strip()
    if note:
        fields["note"] = note
    if not fields:
        print("Responslog overgeslagen.")
        return
    store = Path.home() / ".local" / "share" / "hypnotts4"
    store.mkdir(parents=True, exist_ok=True)
    logfile = store / "responses.jsonl"
    record = {
        "session": str(source),
        "ratings": fields,
        "techniques": [e.data for e in meta if e.kind in {"layer","proof","ifthen","transfer","chain","probe"}],
    }
    with logfile.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Respons opgeslagen: {logfile}")

def main() -> int:
    p = argparse.ArgumentParser(
        description="HypnoTTS4: evidence-aware compiler bovenop stabiele HypnoTTS3 audio-engine"
    )
    p.add_argument("file", nargs="?", help=".hypx of .hyp bestand")
    p.add_argument("-o", "--output", help="audio-uitvoer voor HypnoTTS3")
    p.add_argument("--compiled", help="pad voor gecompileerde .hyp")
    p.add_argument("--compile-only", action="store_true")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--lint", action="store_true")
    p.add_argument("--architecture", action="store_true")
    p.add_argument("--profile", help="JSON-profiel met associatieve lintregels")
    p.add_argument("--no-play", action="store_true")
    p.add_argument("--log-response", action="store_true")
    p.add_argument("--version", action="store_true")
    args = p.parse_args()

    if args.version:
        print(VERSION)
        return 0
    if not args.file:
        p.error("geef een .hypx of .hyp bestand")

    source = Path(args.file).expanduser()
    if not source.exists():
        raise FileNotFoundError(source)

    original = source.read_text(encoding="utf-8")
    compiled_text, meta = compile_hypx(original)
    profile = load_profile(args.profile)
    errors, warnings = lint(compiled_text, profile)

    for w in warnings:
        print("WAARSCHUWING:", w, file=sys.stderr)
    if errors:
        for e in errors:
            print("FOUT:", e, file=sys.stderr)
        return 2

    if args.architecture:
        print_architecture(architecture(meta))

    if args.lint and not (args.compile_only or args.preview):
        print("HypnoTTS4 lint: GESLAAGD")
        return 0

    compiled = Path(args.compiled).expanduser() if args.compiled else source.with_suffix(".compiled.hyp")
    compiled.write_text(compiled_text, encoding="utf-8")
    sidecar = write_sidecar(meta, source, compiled)
    print(f"Gecompileerd: {compiled}")
    print(f"Meta: {sidecar}")

    if args.compile_only:
        return 0

    cmd = find_hypnotts3() + [str(compiled)]
    if args.output:
        cmd += ["--output", args.output]
    if args.preview:
        cmd += ["--preview"]
    elif args.no_play:
        cmd += ["--no-play"]

    result = subprocess.run(cmd)
    if result.returncode == 0 and args.log_response and not args.preview:
        interactive_log(source, meta)
    return result.returncode

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nHypnoTTS4 gestopt.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as e:
        print(f"Fout: {e}", file=sys.stderr)
        raise SystemExit(1)
