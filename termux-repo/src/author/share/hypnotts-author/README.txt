HypnoTTS Session Architect

Gebruik:
  hypnotts-author new
  hypnotts-author clipboard --play
  hypnotts-author import antwoord.txt --play
  hypnotts-author doctor
  hypnotts-author profile

Werking:
1. vraagt in Termux wat voor sessie gewenst is;
2. maakt een doelgerichte prompt voor ChatGPT/Gemini;
3. prompt bevat relevante HypnoTTS4-syntax en hypnose-architectuur;
4. haalt AI-uitvoer terug uit bestand of optioneel Android-klembord;
5. voert persoonlijke lint uit;
6. valideert via hypnotts4 --architecture --compile-only;
7. bewaart .hypx;
8. rendert en speelt desgewenst af.

Optioneel Android-klembord:
  pkg install termux-api
