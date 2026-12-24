# Ontwikkelronde 004 — brongebonden transfer en intrekking
Datum: 27 november 2026. Bewijsstatus: SYNTHETIC_SIMULATION_AND_CI.

## Uitgangspunt en uitvoering
Werkbord OCTO-CORPUS/OCTO-AGENTS, private portfoliosynthese, PR15,
TRIAD_DIRECTION_V02.md, AUTONOMY_LAB.md en WORK_STATE_V04.json gelezen.
De actuele gebruikersopdracht geeft de ontwikkelruimte; de oudere voorstelkaart
is geen uitbreiding daarvan. Alleen nieuwe bestanden op de bestaande branch.
Private corpusinhoud wordt niet naar deze publieke bron gekopieerd. De hele
ruwe corpuscollectie is niet opnieuw beoordeeld. Steward behoudt het werkbord
en PR17; deze overdracht staat hier voor diens volgende readback.

Het vorige head-artifact van run 44756710216, artifact 14638910097, is werkelijk
gedownload: ZIP SHA256 6da17f54f08b1912ebd76dc1e047e262d11977d8bdad53bab7d01f134f2b0c83;
rapport SHA256 a8fb36568d4bf291a49efe43aea2457bee3a1eb9ef537446ecf8e233c28c425d.
JSON exact gelijk aan het vorige lokale rapport. Geen voortgang uit een
cacheveronderstelling afgeleid.

TRANSFER_PROTOCOL_V01.md is vóór de eerste evaluatie geschreven. De nieuwe
module gebruikt het bestaande overlaycontract; de nodule bewaart de oorspronkelijke
bronversie bij kopiëren naar een andere lokale basis. Intrekkingen bewaren
geschiedenis en blokkeren late heractivering. Tests bestrijken ook intrekking
vóór ontvangst, dubbele intrekking, ontbrekende herkomst, verkeerde parent,
onafhankelijke nieuwe overlays en gelijke payloads met meerdere bronnen.

## Werkelijk gemeten
20 nieuwe seedcohorten, 64 continue observaties elk: 1.280 unieke waarnemingen.
C=2, Si=2, SiC_N=2 of 4; 6/8 arm-instanties. Alle vier condities gebruiken dezelfde
gevallen, basisregels en bronregel, zonder training of parameterselectie.
Per conditie zijn er 17.920 arm-waarnemingen; dit zijn afhankelijke herhalingen,
geen 17.920 onafhankelijke taken. De referentie is een afzonderlijk geschreven
basis-dotproduct; taakjuistheid ten opzichte van externe labels is niet gemeten.

| Conditie | Afwijkingen na intrekking | Na herstel | Oude leveringen geaccepteerd | Logische protocolafleveringen |
|---|---:|---:|---:|---:|
| Alleen bronarm trekt in | 9.482 | 9.482 | 240 | 280 |
| Bronversie behouden + intrekking afgeleverd | 0 | 0 | 0 | 560 |
| Ablatie: bronversie bij transfer vervangen | 8.166 | 8.166 | 200 | 560 |
| Eén ontvanger tijdelijk onbereikbaar | 1.316 | 0 | 40 | 560 |

Alle vooraf vastgelegde controles slagen; alle basishashes en gezonde A-overlays
blijven behouden. De ablatietak is een bewust onveilige adapter, geen beveiliging
tegen een kwaadwillige schrijver. Eenzelfde lokale payload uit meerdere bronnen
krijgt de unie van afhankelijkheden: intrekking van één bron kan daardoor ook
nuttig gedrag uit de andere bron conservatief blokkeren.

## Reproduceerbaar bewijs
Codecommit: f096afb3cdc7947c10f0d93a5c77d5ab13509cf1.
39 lokale tests geslaagd, Python 3.12. GitHub-run
[46014398888](https://github.com/ikbenra/WijSAmen-/actions/runs/46014398888)
completed/success, job 140557703957; log bevestigt 39 tests, Python 3.11.18.
Legacy-autonomie 46014398764 en triad 46014398796 zijn eveneens success
teruggelezen. Voor deze proef is alleen het transferartifact byte-inhoudelijk
geverifieerd; andere groene runs leveren geen extra prestatiebewijs.

Artifact 15206085794, octocorpus-transfer-v01, werkelijk gedownload.
ZIP SHA256: 940e1a736911961dce9d4dec54c03fa40f653811e453e42411aa618b85fb1455.
Rapport SHA256: 26fed4b9848874b4e9bdf165d6d07c27511fd8386fbe47f9cfabb3a2b98e2b49.
De uitgepakte bytes zijn exact gelijk aan lokaal. TRANSFER_RESULT_V01.json bewaart
het volledige rapport ook in git; het Actions-artifact vervalt op 27 december 2026.
De vergelijking met het vorige head toont uitsluitend vijf toegevoegde code-,
test-, workflow- en protocolbestanden, nul verwijderingen. Dit verslag, werkstaat,
resultaat en bronselectie worden als aanvullende nieuwe bestanden vastgelegd.

## Wat dit niet vaststelt
Geen direct gemeten of geschatte energie. Berichtaantallen zijn proxies en
sluiten gezonde-overlay-setup en stale-replay-testverkeer uit. Geen vergelijking
van volledige centrale versus gedistribueerde taakcoördinatie onder gelijk
rekenbudget. De nodule is één in-process archief; geen echte transportfouten,
crashbestendigheid, replica, authenticatie of lease. De eerste uitschakeling is
eventual: niet-bereikte armen behouden de overlay tot synchronisatie.
Geen afgeleide leerregels of semantisch gelijkwaardige kopieën worden opgespoord.
Gedeelde regels correleren fouten; 6/8 armen tonen geen onafhankelijk N-voordeel.
Het geobserveerde cohort is voortaan regressiedata, niet opnieuw blinde holdout.

De herkomstkaart blijft intact: biologische passports zijn brongebonden onderzoek;
semiautonome armen en RNA-editing zijn hier ontwerpanalogieën. Deze softwareproef
levert geen nieuw biologisch feit, evolutionaire causaliteit, materiaalbewustzijn,
meta-leren of structurele groei op. C/Si/SiC/N blijven voorlopige labels.

## Ondubbelzinnig hervatpunt
Voeg een aparte v02-proef toe met een expliciete logische klok en begrensde
overlaygeldigheid. Vergelijk onbeperkt gecachte overlays met vooraf vastgelegde
leasewaarden bij kopuitval; gebruik nieuwe reserveseeds en een extern beschreven
actieschema. Meet maximale duur van ongewenst restgedrag én verlies van nuttige
acties bij onschuldige vertraging. Falsificatie: een verlopen overlay werkt nog,
een laat bericht heractiveert haar, of een gezonde nieuwe versie wordt ten onrechte
ingetrokken. Eerst klok-/leasecontract vastleggen; dan pas de proef uitvoeren.
Main, biologische passports en de andere projecteigenaren blijven buiten deze stap.
