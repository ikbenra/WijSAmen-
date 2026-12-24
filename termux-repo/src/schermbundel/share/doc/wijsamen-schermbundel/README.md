# WijSAmen Schermbundel

Maak op jouw eigen verzoek een reeks schermafbeeldingen en bewaar die als één ZIP. De bediening staat in het Android-meldingenpaneel en is bereikbaar terwijl ChatGPT op de voorgrond staat.

De opname begint alleen nadat je zelf op **Start** tikt. Er is geen automatische start bij opstarten en de afbeeldingen worden niet automatisch verstuurd. De opname ziet gedurende de sessie het actieve scherm, dus ook andere apps als je die opent. Android kan beveiligde vensters zwart maken.

## Nodig op Android

- Termux met `python` en `termux-api` (APT-afhankelijkheden van dit pakket).
- De losse **Termux:API Android-app**, met dezelfde herkomst/ondertekening als Termux, en toestemming voor meldingen.
- Een draaiende Shizuku-service en de door Shizuku geëxporteerde `rish` en `rish_shizuku.dex`, met toestemming voor Termux.
- Een zichtbare Termux-sessie of een werkende achtergrondservice. Android kan achtergrondprocessen onderbreken. De meldingsknoppen en snelheid moeten op het toestel zelf worden getest.

Richtwaarde is **twee beelden per seconde**; langzamere telefoons, Shizuku of Android-beperkingen kunnen een lagere werkelijke snelheid opleveren. Tijdstempels in `manifest.json` laten zien wanneer beelden werden gevraagd.

## Eerste keer instellen

1. Installeer de bijpassende Termux:API Android-app en sta meldingen toe.
2. Zet Shizuku aan en exporteer de rish-shell volgens de Shizuku-app. Op Android 14 moet de dex in de privéopslag van Termux staan en niet beschrijfbaar zijn. Stel het pad van het al aanwezige script in, bijvoorbeeld:

   ```sh
   wijsamen-scherm rish ~/shizuku/rish
   wijsamen-scherm doctor
   ```

   Bewaar `rish` en de bijbehorende `rish_shizuku.dex` samen. `doctor` controleert een shell-opdracht, niet de echte beeldopname.
3. Geef eventueel toegang tot Downloads: `termux-setup-storage`. Zonder die toegang worden bundels in `~/WijSAmen-Schermafbeeldingen` gezet.
4. Zet de knoppen in het meldingenpaneel:

   ```sh
   wijsamen-scherm bediening
   ```

## Gebruik

Open het meldingenpaneel boven ChatGPT en tik **Start**. Sluit het paneel; na twee seconden begint de opname. Tik na het antwoord op **Stop + bewaar**. Na het bundelen meldt de app de ZIP-naam. De volgende druk op Start begint een nieuwe bundel.

Met gedeelde opslag staan bundels in `Download/WijSAmen-Schermafbeeldingen/`. De ZIP bevat genummerde PNG-bestanden en `manifest.json`. Het meldingenpaneel zelf kan bij starten of stoppen ook in beeld komen.

Alternatieven vanuit Termux: `wijsamen-scherm start`, `wijsamen-scherm stop`, `wijsamen-scherm status`. Als Android een opname onderbreekt, probeer `wijsamen-scherm herstel`: complete tijdelijke PNG's worden dan in een ZIP bewaard. Geen beelden betekent geen ZIP. Er wordt gestopt bij 30 minuten, 2 GiB aan afbeeldingen of minder dan 128 MiB vrije opslag.

Bij problemen: `wijsamen-scherm doctor`; controleer of Shizuku draait, Termux toestemming heeft, beide rish-bestanden in privéopslag staan en de Termux:API-app met Termux overeenkomt. Druk opnieuw op `wijsamen-scherm bediening` als de Android-melding is verdwenen.
