# OctoCorpus ronde 007 — 18 december 2026

## Vaste intentie en randvoorwaarden
Vertrek: EVOLUTION-20261203, TRIAD_DIRECTION_V02 en WORK_STATE_V07. Digitale,
omkeerbare ontwikkeling op PR15; main en historische projectbestanden intact.
C2/Si2/SiC_N2 of4 blijven architectuurlabels. Geen dierproef, fysieke actuatie,
uitgave, merge, outreach of claim van leven/bewustzijn.

## Veranderbare strategie
De vorige ronde valideerde import/replay, maar liet onderbroken opslag open.
STORAGE_PROTOCOL_V01.md is vóór de eerste evaluatie geschreven. Nieuwe store:
onveranderlijke snapshotobjecten, commitrecords met vorige receipt en snapshotdigest,
exclusieve schrijverslock, fsync van bestand/directory en publicatie via hardlink.
Er wordt geen bestaand snapshot of commitrecord overschreven. Stagebestanden blijven
in de store; tijdelijke proefdirectories worden na de proef opgeruimd.

Herstel verifieert de keten en actuele externe receipt. Vóór publicatie kan het de
vorige bevestigde generatie teruggeven. Een zichtbaar nieuw commitrecord met alleen
een oude externe receipt leidt tot weigering. Dit voorkomt dat een verloren
bevestiging wordt ingevuld als completed, maar vraagt latere reconciliatie.

## Actuele geverifieerde werkstaat
Werkbord, kaarten, horizon, private portfoliosynthese, PR15, architectuurdocumenten,
lab en WORK_STATE_V07 gelezen. Prototype-/architectuurblobs tegen lokale bronkopie
gecontroleerd; geen verschillen. Private synthese geeft context, geen herbeoordeling
van alle ruwe corpusgesprekken; geen private inhoud naar GitHub gekopieerd.
Steward en andere projecten behouden hun eigen implementatie-eigenaarschap.
Main bij aanvang: 956549aacdc7bd72e81c7863e4ebcea9cc205073.

Codecommit: 696c420c64f520333d8ef38c1296e89b6cdd67bf.
67 lokale tests geslaagd; cloudbewijs en artifact staan in WORK_STATE_V08.json.
GitHub-run [50312706145](https://github.com/ikbenra/WijSAmen-/actions/runs/50312706145)
completed/success op dezelfde commit, job155194777403; log bevestigt67 tests.
Artifact17234096336 werkelijk gedownload; ZIP SHA256
0e9a3f62c2a18a26216b6d8223344c307452ef903ee26f6d0dc15365cc58439e.
Rapport SHA256 e7e71384809806a585d177b630e36a3cc2b3d9a0459bd1f0d2c4335353e8de44.
Uitgepakte rapportbytes exact gelijk aan lokaal. Volledige uitvoer wordt ook in
STORAGE_RESULT_V01.json bewaard; cloudartifact vervalt op17 januari2027.

### Werkelijk uitgevoerde proef
20 nieuwe seeds x twee armconfiguraties =40 bundels. C2/Si2/SiC_N2 of4 per bundel,
16 continue observaties per seed =320 unieke inputs. Geen fit, optimizer of keuze
op de scores. Alle opslagvarianten krijgen dezelfde oude/nieuwe bundel en dezelfde
acht onderbrekingspunten. De nieuwe bundel trekt een B-overlay in; na herstel wordt
iedere arm gereplayd en tegen een afzonderlijk geschreven basis-dotproduct getoetst.

640 schrijvende kindprocessen zijn abrupt met os._exit(79) gestopt:320 voor de
nieuwe store en320 voor de tweebestandenbaseline. De nieuwe store is in320 verse
leesprocessen gecontroleerd; de beide pair-readers draaien in het ouderproces.
40 extra verse processen controleren succesvolle commits. Dit verschil in
procesopzet is expliciet en vormt geen gemeten snelheidsvergelijking.

| Opslagvariant | Oude toestand exact | Expliciet geweigerd | Foutief bevestigd |
|---|---:|---:|---:|
| Onveranderlijk snapshot + commitrecord | 240 | 80 | 0 |
| Twee direct bijgewerkte bestanden, strikte controle | 0 | 320 | 0 |
| Dezelfde bestanden, payloadcontrole uitgeschakeld | 0 | 200 | 120 |

Beide strikte varianten voorkomen foutieve bevestiging. De nieuwe variant behoudt
de oude toestand in de zes fasen vóór commitpublicatie; na publicatie zonder actuele
receipt weigert zij in de overige twee fasen. De ablatietak toont waarom alleen
het losse anchorbestand controleren onvoldoende is. Dit is beschikbaarheidswinst
op deze vaste schrijfgrenzen, geen algemeen bewijs van een betere database.

Alle40 succesvolle nieuwe commits zijn exact in verse processen hersteld; alle40
oude receipts zijn daarna geweigerd. De67 tests omvatten ook historische
bytebehoud, stale writer, orphan/stagebestanden, corrupte payload, truncated
commitrecord, generatiegat, ontbrekende receipt en ongeldige invoer.

Grenzen: werkelijke procesafbreking met OS-cache nog aanwezig, geen stroomuitval,
blockdevicefault, fysiek experiment of universele crashgarantie. POSIX link/fsync/flock
is vereist. De externe actuele receipt is een blijvende vertrouwens- en
beschikbaarheidsafhankelijkheid; die opslag is niet atomisch mee bevestigd.
Hashes zijn geen authenticatie. Readers scannen de hele geschiedenis en writers
delen één lock; schaalbaarheid, gelijktijdige schrijvers en multi-hostherstel zijn
niet experimenteel vastgesteld. Stage/opruimbeleid blijft open.
Geen energie gemeten of geschat; geen snelheidstest of volledige centrale versus
gedistribueerde taakkwaliteitsvergelijking onder gelijk budget. Het bekeken
cohort is voortaan regressiedata, geen onafhankelijke blinde benchmark.

## Historisch geheugen, bronnen en Steward-handoff
Voorganger: WORK_STATE_V07 / AUTONOMY_RUN_006. Artifact16530142252 van run48801418326
opnieuw gedownload; ZIP-checksum7c128dc79bd413dc44f636390f6f8b4b44007ee7fb74100239bb2274073afe74
gecontroleerd en rapportbytes exact gelijk aan RECOVERY_RESULT_V01.json.

Biologische achtergrond en hypothetische overdracht blijven gescheiden in
STORAGE_PROTOCOL_V01.md. Primaire bron: Birk et al., Cell (8 juni2023),
doi:10.1016/j.cell.2023.05.004,
https://www.sciencedirect.com/science/article/pii/S0092867423005238.
Omgeving=opslagonderbreking, diversiteit=verschillende lokale basisregels,
herstel=bevestigde generatie terughalen. Dit test softwarecontinuïteit; geen
biologische opslag of diversiteitsvoordeel. Octopus is vertrekpunt.
Technische API-bron: https://docs.python.org/3/library/os.html — link/fsync.
Geen OctoAgents-literatuur toegevoegd zonder noodzakelijke ontwerpbeslissing.

Overdraagbaar checkpoint: WORK_STATE_V08.json verwijst naar protocol, volledige
STORAGE_RESULT_V01.json, dit verslag en echte cloudrun. Steward houdt het werkbord;
er is geen externe boodschap verzonden en geen tweede implementatie overgenomen.

Ondubbelzinnig hervatpunt: declareer vóór de volgende proef één idempotente
reconciliatieroute voor durable commit met verloren receipt. Test herhaalde
statusvragen, stale externe receipt en conflicterende opvolgers op nieuwe
reserveseeds. Succes=exact één geverifieerde uitkomst of expliciete weigering,
nooit een oude receipt stilzwijgend als actueel accepteren. Automatisch vervolg
alleen na vastgestelde actuele receipt; echte powercut/andere filesystems apart.
