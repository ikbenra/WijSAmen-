# OctoCorpus ronde 005 — 4 december 2026

## Vaste intentie en randvoorwaarden
EVOLUTION-20261203 verbindt voortbestaan, herstel en diversiteit met de bestaande
OctoCorpus-richting. Alleen toetsbare digitale ontwikkeling binnen PR15, geen
bewustzijns- of levensclaim; C/Si/SiC/N zijn architectuurlabels. Main en bestaande
bestanden worden niet gewijzigd. Geen merges, fysieke experimenten, uitgaven,
secrets of outreach. Octopus is een inspiratiebron, geen verplicht eindmodel.

## Veranderbare strategie
De vorige ronde toonde dat intrekking een onbereikbare arm niet direct bereikt.
Daarom krijgt een overlay nu een uitgiftetijd, onverlengbare deadline en writer_epoch.
Een monotone lokale klok begrenst de actieve geldigheid. Late verlopen berichten,
oude epochs en conflicterende berichten binnen hetzelfde epoch worden geweigerd.
Historie blijft behouden; een nieuw geldig epoch kan na expiry herstellen.
Permanente intrekking blijft ook bij een hoger epoch gelden.

LEASE_PROTOCOL_V01.md is vóór de eerste evaluatie geschreven. Vier vooraf gekozen
strategieën: onbeperkt, 2 ticks, 5 ticks en een vaste mix per armtype. Geen parameters
zijn op de evaluatie aangepast, geen winnaar geselecteerd en geen optimizer gebruikt.
De kop wordt gemodelleerd als een uitgifteschema, niet als een echte netwerkserver.

## Actuele geverifieerde werkstaat
Werkbord, horizon, private portfoliosynthese, PR15, TRIAD_DIRECTION_V02.md,
AUTONOMY_LAB.md en WORK_STATE_V05.json gelezen. De private synthese is context,
niet een nieuwe beoordeling van alle ruwe corpusgesprekken; geen private inhoud
gepubliceerd. Alle gekopieerde projectbronnen zijn tegen actuele Git-blobs gehasht.

Codecommit: 1a216dd7b68b5c63f0df32a6e3495d1a441cf26a.
49 lokale tests geslaagd; cloudrun
[47353102622](https://github.com/ikbenra/WijSAmen-/actions/runs/47353102622)
completed/success op dezelfde commit, job 145110422253. Het gedownloade log meldt
49 tests. De epoch-ablatie laat zien dat een nog niet verlopen oud bericht zonder
epochcontrole een nieuwere regel overschrijft; met controle wordt dit geweigerd.
Tests behandelen ook expirygrens, replay, toekomstige uitgifte, teruglopende klok,
nieuwe geldige versie na expiry, permanente intrekking en gezonde andere context.

Artifact 15851286056, octocorpus-lease-v01, gedownload en ZIP SHA256 geverifieerd:
1b1c8ebff1921bd462349770ac8e2bf9445a7fde2b8d7dcf57d811861d9994a6.
Rapport SHA256: 3ee2e96f98fe63e8b24f4dd99873a90bc77f0f9e629e36ced4231e872825b07f.
Uitgepakte rapportbytes exact gelijk aan lokaal. LEASE_RESULT_V01.json bewaart
het volledige rapport ook in git; cloudartifact vervalt op 3 januari 2027.

20 nieuwe seeds x 32 continue observaties = 640 unieke waarnemingen. C2/Si2/SiC_N2
of4, totaal 6/8 armen. Per strategie dezelfde gevallen, berichtvertragingen en
2.800 geplande berichten. De onafhankelijke basisreferentie is een afzonderlijk
geschreven dotproduct, geen extern taakbenchmark. Uitval duurt ticks 3..9; daar
is terugval naar de basis gewenst. Buiten die periode is de overlay gewenst.

| Strategie | Afwijkende acties tijdens uitval | Gemiste nuttige acties buiten uitval | Maximale duur restgedrag vanaf uitval |
|---|---:|---:|---:|
| Onbeperkt | 38.066 | 6.590 | 7 ticks |
| 2 ticks | 2.662 | 24.096 | 1 tick |
| 5 ticks | 21.752 | 13.453 | 4 ticks |
| Gemengd | 12.066 | 18.967 | 4 ticks |

Noemers per strategie: 62.720 arm-waarneming-ticks tijdens uitval en 89.600
buiten uitval. Dit zijn gecorreleerde herhalingen, geen onafhankelijke taken.
Kortere geldigheid beperkt restgedrag, maar verlaagt beschikbaarheid onder dezelfde
vertraging. Gemengd ligt tussen de homogene varianten en is geen universele winnaar.
Gezonde A-context bleef behouden. De herstelcontrole betreft gedrag onmiddellijk
na geaccepteerde verse levering; zij bewijst geen continue beschikbaarheid of
gegarandeerd herstel bij blijvende uitval. Berichten die na tick 16 zouden aankomen
blijven buiten het observatievenster, gelijk voor alle strategieën.

Grenzen: betrouwbare gesynchroniseerde logische klokken, eerlijke writer-identiteit,
in-process transport, ontworpen actieschema, gedeelde basisregels uit het
oudere ontwerp en continue nieuwe inputs. Geen echte netwerk-, crash-, authenticatie-
of clock-skewproef. Geen wetenschappelijk meta-leren, N-voordeel, structurele groei
of onafhankelijk geëvolueerde diversiteit. Geen direct gemeten of geschatte energie;
ticks en berichten zijn proxies. Het geobserveerde cohort wordt regressiedata.
Geen volledige centraal/decentraal/hybride kwaliteitsvergelijking bij gelijk budget.

## Historisch geheugen, bronnen en overdracht
Voorganger: WORK_STATE_V05.json / AUTONOMY_RUN_004.md. Vorig artifact 15206085794
van run 46014398888 opnieuw gedownload; ZIP-checksum gecontroleerd en uitgepakt
rapport exact gelijk aan TRANSFER_RESULT_V01.json. Geen oude run als nieuwe test
gepresenteerd. Historie blijft in afzonderlijke versiebestanden.

Biologische kernbron en afbakening staan in LEASE_PROTOCOL_V01.md:
Birk et al., Cell (2023), doi:10.1016/j.cell.2023.05.004. Het empirische mechanisme
is omgevingsafhankelijke RNA-recodering; softwaredeadlines zijn onze technische
hypothese. De overdracht naar duurzame nieuwe bestaansvormen blijft voorlopig:
omgevingsafhankelijkheid = vertraging/uitval, diversiteit = verschillende vaste
geldigheidsduren en basisregels, herstel = nieuwe geldige versie na terugval.
Dit test geen biologische levensvatbaarheid of evolutie. Geen OctoAgents-literatuur
toegevoegd zonder noodzakelijke concrete ontwerpbeslissing.

Steward-handoff: eigenaar PR15 heeft deze leasepoort voltooid. Bron: dit verslag,
LEASE_PROTOCOL_V01.md, LEASE_RESULT_V01.json, WORK_STATE_V06.json en de cloudrun.
Steward behoudt het werkbord; Neumann en Evolution Engine behouden eigen taken.
Geen bericht verzonden en geen tweede implementatie gestart.

Volgende stap: leg vóór uitvoering een afzonderlijk klok-/herstartcontract vast;
vergelijk vertrouwde klok met vooraf begrensde afwijking van -1/0/+1 tick en
herstart uit checkpoint op nieuwe reserveseeds. Meet restgedrag én gemiste nuttige
acties. Falsifier: verlopen regels herleven na klokreset, epoch-watermarks gaan
verloren, of gezonde onafhankelijke versies worden ingetrokken. Geen lease kiezen
op basis van deze reeds bekeken resultaten zonder nieuw evaluatiecohort.
