# Opslag-/bevestigingscontract — 18 december 2026, vóór evaluatie

## Vaste intentie en randvoorwaarden
WORK_STATE_V07, TRIAD_DIRECTION_V02 en EVOLUTION-20261203 blijven uitgangspunt.
Digitale, omkeerbare toevoegingen op PR15. Historie blijft behouden; main en
andere projecten worden niet gewijzigd. C/Si/SiC/N zijn voorlopige labels.

## Veranderbare strategie
Hypothese: een volledig gesynchroniseerd onveranderlijk snapshot plus een atomisch
gepubliceerd commitrecord bewaart de vorige bevestigde toestand tijdens een
onderbroken update beter dan twee los bijgewerkte bestanden. Veilig herstel vereist
een extern bekende actuele receipt. Die receipt bindt generatie, snapshotdigest
en vorige receipt samen. Zonder overeenkomst geen completed-status.

Op lokale Linux-filesystem: exclusieve schrijverslock; stagebestand exclusief
aanmaken, volledig schrijven en fsync; hardlink publiceren zonder overschrijven;
directory fsync; commitrecord identiek publiceren en directory fsync; dan pas
receipt teruggeven. Zowel snapshot als commitrecord blijven bewaard, inclusief
stagebestanden. Herstel controleert keten, alle objectdigests en actuele receipt.
Een zichtbare nieuwe generatie zonder overeenkomende externe receipt veroorzaakt
expliciete weigering; een verloren bevestiging wordt dus niet als succes geraden.
De externe receiptopslag zelf is nog geen onderdeel van deze transactie.

Vooraf gekozen acht killpunten: na halve dataschrijf, na data-fsync, na data-link,
na data-directory-fsync, na halve manifestschrijf, na manifest-fsync, na manifest-link,
na manifest-directory-fsync maar vóór return. Kindproces stopt met os._exit(79),
zodat Python geen normale cleanup uitvoert. Volgend vers proces leest de bestanden.
Dit test procesafbreken met zichtbare OS-cache, geen stroomuitval of blockdevice.

Nieuwe seeds 107001..107020, configuraties C2/Si2/SiC_N2 of4. Per cohort één bundel
met alle arm-snapshots, 16 continue waarnemingen per seed. Vergelijk elke killfase
bij exact dezelfde oude en nieuwe bundel en externe oude receipt:
1. Onveranderlijke generatie + strikt commit-/receiptcontract.
2. Twee direct bijgewerkte bestanden met strikte hash-/receiptcontrole.
3. Dezelfde twee bestanden zonder payload-hashcontrole (negatieve ablatie).
Na echte succesvolle commit moet een nieuw proces exact de nieuwe bundel laden;
de oude receipt moet daarna geweigerd worden. Replay elke herstelde arm via het
bestaande RecoverableArm-contract. Geen optimizer, parameterselectie of afgeleide
prestatiebeloning. Tel oude-exact, nieuwe-exact, expliciete weigering en foutief
bevestigde/gedeeltelijke toestand. Veiligheid: nul foutieve bevestigingen in1/2;
beschikbaarheid: oude-exact vóór publicatie in1; ablatie3 moet falen aantonen.

## Actuele werkstaat en grenzen
Veronderstelt lokale POSIX hardlink/fsync/flock-semantiek, eerlijke processen en een
betrouwbare externe receipt. Geen authenticatie, netwerkfilesystem, echte powercut,
multi-hostconsensus, beschermde receiptservice, automatische orphan-opruiming of
kwaadwillige filesystembeheerder. Journal en anchor worden in één commitrecord
gebonden; een externe acknowledgement wordt expliciet apart behandeld. Geen
energiecijfers uit fsync-aantallen afleiden. Geen gelijke-taakbenchmark van volledige
centrale/gedistribueerde agentcoördinatie. Bekeken cohorten worden regressiedata.

## Historisch geheugen en biologische verbinding
Birk et al., Cell (8 juni 2023), doi:10.1016/j.cell.2023.05.004,
Temperature-dependent RNA editing in octopus extensively recodes the neural proteome.
Primaire peer-reviewed achtergrond: bij Octopus bimaculoides verandert temperatuur
de RNA-recodering en onderzochte neurale eiwitfuncties. Tijdelijke functionele
variatie is biologisch aangetoond; onveranderlijke softwaregeneraties zijn onze
ontwerphypothese. Omgeving=onderbreking tijdens opslag; diversiteit=verschillende
lokale basisregels in de bundel; herstel=ongewijzigde bevestigde generatie terughalen.
Geen biologische opslagclaim, dierproef, nieuw leven of bewustzijn aangetoond.
Octopus blijft vertrekpunt, geen verplicht eindmodel.

Hervatpunt: expliciet receiptverlies na durable commit afhandelen via een
idempotente status-/bevestigingsroute, zonder oude receipt als actuele waarheid
te aanvaarden. Daarna pas echte powercut-/andere-filesystemproeven overwegen.
