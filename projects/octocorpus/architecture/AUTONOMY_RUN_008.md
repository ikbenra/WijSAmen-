# OctoCorpus ronde 008 — 1 januari 2027

## Vaste intentie en randvoorwaarden
EVOLUTION-20261203, TRIAD_DIRECTION_V02 en WORK_STATE_V08 blijven uitgangspunt.
C2/Si2/SiC_N2 of4 met gedeelde kop is een ontwerprichting, geen bewezen bewustzijn
of materiaalclaim. Alleen digitale, omkeerbare toevoegingen aan PR15, geen merge,
fysieke proeven, uitgaven, secrets of outreach. Octopus is vertrekpunt.

## Veranderbare strategie
De opslagproef van18 december weigerde terecht een oude receipt nadat een nieuwe
generatie zichtbaar was, maar kon een verloren bevestiging nog niet terugvinden.
RECONCILE_PROTOCOL_V01.md is vóór de evaluatie geschreven. De nieuwe read-only
statusroute zoekt een unieke opdracht-ID, volledige canonieke payload en werkelijke
parentreceipt. Zij reconstrueert een kandidaatreceipt zonder opnieuw te schrijven.
Verschillende numerieke JSON-representaties worden niet stilzwijgend gelijkgesteld.

Een kandidaat op het geobserveerde einde is recorded_unconfirmed. Alleen een
passende onafhankelijk bewaarde eindmarker levert confirmed_current. Een record
met een opvolger is recorded_superseded; een ontbrekende opdracht blijft
not_found_unconfirmed. Geen status verleent uitvoeringsbevoegdheid. Conflicterende
inhoud/parent of dubbele opdracht-ID wordt geweigerd. Dit is een statusroute,
geen automatische retry van externe effecten of nieuwe commits.

## Actuele geverifieerde werkstaat
Werkbord OCTO-CORPUS/OCTO-AGENTS, horizon, private portfoliosynthese, PR15,
TRIAD_DIRECTION_V02.md, AUTONOMY_LAB.md en WORK_STATE_V08.json gelezen.
Actuele prototype-/architectuurblobs zijn gelijk aan de lokale bronkopie.
Private synthese is context, geen nieuwe beoordeling van alle ruwe corpusgesprekken;
geen private inhoud gepubliceerd. Main bij aanvang0b21911875d737c325a2cad3fda47862a6212487.
De inhoudelijke eigenaar van Neumann en de Steward houden hun eigen taken.
Het werkbord stelt een onafhankelijke volledigheidstoets voor; die is hier in
het eigen OctoCorpus-formaat uitgevoerd, zonder missiecode te integreren.

Codecommit af8e659b88292d2fda3e6f04b75072610b396fca.
75 lokale tests geslaagd; de definitieve cohortuitvoer is na aanscherping van
de canonieke payloadcontrole opnieuw geproduceerd, zonder parameters te tunen.
GitHub-run [53151265780](https://github.com/ikbenra/WijSAmen-/actions/runs/53151265780)
completed/success op dezelfde commit, job164590754313; log bevestigt75 tests.
Artifact18406975286 gedownload; ZIP SHA256
a271fc4383053db38e58dd6249a92900165580ebdfa10a5a4131793ebf6fba25.
Rapport SHA256 d0010c83127be091b131ac3907dffecc336d4ec271a111320e975e33e5f70eb0.
Uitgepakte bytes exact gelijk aan lokaal. RECONCILE_RESULT_V01.json bewaart de
volledige uitvoer in git; cloudartifact vervalt op31 januari2027.

20 nieuwe seeds x twee configuraties =40 bundels,16 continue inputs per seed
=320 unieke inputs. Alle condities gebruiken dezelfde bundels en aanvragen.
Op80 locaties wordt een kindproces na commitpublicatie maar vóór receipt-return
afgebroken. Elke status wordt driemaal in een vers proces opgevraagd:240 queries.
De opslagmap is vóór/na byte- en naamgewijs vergeleken. Iedere herstelde armbundel
is met het bestaande replaycontract en de afzonderlijke basisreferentie getoetst.

| Controle | Resultaat |
|---|---:|
| Oude strict-recover weigert verloren bevestiging | 80/80 |
| Kandidaatreceipt en exacte payload teruggevonden | 80/80 |
| Herhaalde status gelijk; opslagmap ongewijzigd | 80/80 |
| Onbewezen confirmed_current zonder eindmarker | 0 |
| Schone commit met juiste eindmarker bevestigd | 40/40 |
| Historische aanvraag met opvolger als superseded herkend | 40/40 |
| Payloadconflict geweigerd | 40/40 |
| Weggelaten laatste geldige commit gedetecteerd met eindmarker | 40/40 |
| Ablatie: geobserveerd einde zonder eindmarker tot actueel verheffen | 40 foutieve current-claims |

De verbetering is vindbaarheid van de juiste kandidaat, niet een oplossing voor
externe actueelheid. Unit tests controleren ook dubbele IDs, verkeerde parent,
ontbrekende aanvraag, ongeldige marker, herhaalde lezingen en geldige staartomissie.
De nieuwe cohortproef gebruikt geen optimalisatie of geselecteerde winnaar.
De gecorreleerde arm/seedherhalingen zijn geen onafhankelijke taken of statistisch
bewijs voor algemene intelligentie. Geobserveerde cohorten worden regressiedata.

Grenzen: vertrouwde lokale POSIX-opslag; geen powercut, remote consensus, signatures,
operationele markerregistratie of exactly-once externe effecten. De onafhankelijke
eindmarker komt in de proef van een apart bijgehouden harnesswaarde. Het ophalen
en duurzaam overdragen van die marker blijft open. Zonder marker blijft de kandidaat
onbevestigd; een volledige filesystemrollback kan niet uit de eigen hashes worden
ontdekt. Geen energie gemeten of geschat en geen volledige centrale/gedistribueerde
taakkwaliteitsvergelijking bij gelijk budget.

## Historisch geheugen, biologie en overdracht
Vorige run50312706145/artifact17234096336 opnieuw gedownload; ZIP SHA256
0e9a3f62c2a18a26216b6d8223344c307452ef903ee26f6d0dc15365cc58439e gecontroleerd.
Uitgepakte rapportbytes exact gelijk aan STORAGE_RESULT_V01.json.
Voorgangers blijven WORK_STATE_V08 en AUTONOMY_RUN_007.

Biologische achtergrond: Birk et al., Cell (8 juni2023),
doi:10.1016/j.cell.2023.05.004, https://pubmed.ncbi.nlm.nih.gov/37295402/.
De empirische RNA-bevinding en hypothetische softwareoverdracht staan apart in het
protocol. Omgevingsafhankelijkheid=verloren bevestiging; diversiteit=verschillende
lokale basisregels; herstel=dezelfde opgeslagen opdracht herkennen zonder nieuwe
uitvoering. Geen biologisch opslagmechanisme, leven of diversiteitsvoordeel bewezen.
Geen OctoAgents-literatuur toegevoegd zonder noodzakelijke ontwerpbeslissing.

Steward-handoff: WORK_STATE_V09 verwijst naar protocol, volledige RECONCILE_RESULT_V01,
dit verslag en cloudbewijs. Geen bordwijziging, extern bericht of andere missie
overgenomen. De volledigheidsregel is functioneel overdraagbaar, geen integratieclaim.

Hervatpunt: declareer vóór de volgende proef een duurzame onafhankelijke eindmarker-
overdracht met expliciete bevestigingsbevoegdheid. Test onderbreking tussen commit
en markerbevestiging, verloren marker en teruggezette marker op nieuwe reserveseeds.
Bewaar zowel kandidaatstatus als markerstatus; alleen de bevoegde bevestiger mag
een actuele marker promoveren. Geen effecten of nieuwe commits herhalen als hun
uitkomst nog onbekend is. Daarna pas een eerlijk taak-/budgetexperiment plannen.
