# WijSAmen Schermbundel

Maak op jouw eigen verzoek een reeks schermafbeeldingen en bewaar die als één ZIP. De bediening staat in het Android-meldingenpaneel en is bereikbaar terwijl ChatGPT op de voorgrond staat.

De opname begint alleen nadat je zelf op **Start** tikt. Er is geen automatische start bij opstarten en de afbeeldingen worden niet automatisch verstuurd. De opname ziet gedurende de sessie het actieve scherm, dus ook andere apps als je die opent. Android kan beveiligde vensters zwart maken.

## Nodig op Android

- Termux met `python` en `termux-api` (APT-afhankelijkheden van dit pakket).
- De losse **Termux:API Android-app**, met dezelfde herkomst/ondertekening als Termux, en toestemming voor meldingen.
- Een draaiende Shizuku-service en de door Shizuku geëxporteerde `rish` en `rish_shizuku.dex`, met toestemming voor Termux.
- Toegang tot gedeelde Downloads via `termux-setup-storage`. Een kortlevende verborgen map daarin laat rish en Termux elk beeld uitwisselen; de map wordt na een gewone stop verwijderd.
- Een zichtbare Termux-sessie of een werkende achtergrondservice. Android kan achtergrondprocessen onderbreken. De meldingsknoppen en snelheid moeten op het toestel zelf worden getest.

Richtwaarde is **twee beelden per seconde**; langzamere telefoons, Shizuku of Android-beperkingen kunnen een lagere werkelijke snelheid opleveren. Met een aanwezig `ffmpeg` en een ondersteund Android-beeldformaat worden ruwe beelden tijdens het opnemen op de achtergrond zonder kwaliteitsverlies omgezet in PNG. Er wachten hooguit twee ruwe beelden op omzetting. Zonder `ffmpeg`, of met een ander beeldformaat, gebruikt het pakket de langzamere PNG-methode. Valt de doorlopende rish-verbinding weg, dan probeert de opname verder te gaan met een afzonderlijke rish-oproep per beeld. Tijdstempels in `manifest.json` laten zien wanneer beelden werden gevraagd.

## Eerste keer instellen

1. Installeer de bijpassende Termux:API Android-app en sta meldingen toe.
2. Zet Shizuku aan en exporteer de rish-shell volgens de Shizuku-app. Op Android 14 moet de dex in de privéopslag van Termux staan en niet beschrijfbaar zijn. Stel het pad van het al aanwezige script in, bijvoorbeeld:

   ```sh
   wijsamen-scherm rish ~/shizuku/rish
   wijsamen-scherm doctor
   ```

   Bewaar `rish` en de bijbehorende `rish_shizuku.dex` samen. `doctor` controleert een shell-opdracht, niet de echte beeldopname.
3. Geef toegang tot Downloads: `termux-setup-storage`. De beeldopname gebruikt dit ook om tijdelijke afbeeldingen met rish uit te wisselen.
4. Zet de knoppen in het meldingenpaneel:

   ```sh
   wijsamen-scherm bediening
   ```

   Voer dit eenmaal uit in een gewone Termux-sessie. Alleen de specifieke Android-runtimevariabelen worden lokaal onthouden, zodat de meldingsknop ook met een kleinere achtergrondomgeving kan werken.

## Gebruik

Open het meldingenpaneel boven ChatGPT en tik **Start**. Sluit het paneel; na twee seconden begint de opname. Tik na het antwoord op **Stop + bewaar**. Na het bundelen meldt de app de ZIP-naam. De volgende druk op Start begint een nieuwe bundel.

Ook tijdens het opstarten kun je Stop gebruiken: zodra Start de opname heeft gereserveerd, blijft een stopverzoek behouden tot de opnamewerker het verwerkt. Controleer bij snel achter elkaar tikken de melding voor de uiteindelijke status.

Als Android een beeldpoging afwijst, bijvoorbeeld bij sommige beveiligde schermen, wacht de opname en probeert zij na enkele seconden opnieuw. **Stop + bewaar** blijft beschikbaar en reeds gemaakte beelden blijven bewaard. In de ZIP staat het aantal mislukte beeldpogingen; de reden kan ook iets anders dan een beveiligd scherm zijn. Een beveiligd venster kan ook als zwart beeld verschijnen zonder dat Android een fout teruggeeft. Android of de betreffende app kan daarnaast zelf een waarschuwing tonen. De beveiliging van apps wordt niet omzeild.

Met gedeelde opslag staan bundels in `Download/WijSAmen-Schermafbeeldingen/`. De ZIP bevat genummerde PNG-bestanden en `manifest.json`. Het meldingenpaneel zelf kan bij starten of stoppen ook in beeld komen.

Alternatieven vanuit Termux: `wijsamen-scherm start`, `wijsamen-scherm stop`, `wijsamen-scherm status`. Als Android een opname onderbreekt, probeer `wijsamen-scherm herstel`: complete tijdelijke PNG's en ondersteunde ruwe beelden worden dan in een ZIP bewaard. Voor het herstellen van ruwe beelden is `ffmpeg` nodig. Geen beelden betekent geen ZIP. Er wordt gestopt bij 30 minuten, 2 GiB aan afbeeldingen of minder dan 128 MiB vrije opslag. Bij een onderbreking kan een tijdelijke verborgen map blijven bestaan voor herstel.

Bij problemen: `wijsamen-scherm doctor` toont ook de laatst bewaarde opnamefout en eventuele rish-melding. Met `wijsamen-scherm doctor --beeld` vraag je expliciet één echte beeldtest; het beeld wordt gecontroleerd en niet opgeslagen. Controleer of Shizuku draait, Termux toestemming heeft, beide rish-bestanden in privéopslag staan en de Termux:API-app met Termux overeenkomt. Druk opnieuw op `wijsamen-scherm bediening` als de Android-melding is verdwenen.
