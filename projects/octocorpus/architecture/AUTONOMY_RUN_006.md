# OctoCorpus ronde 006 — 11 december 2026

## 1. Vaste intentie en randvoorwaarden
EVOLUTION-20261203: onderzoek herstelbare, diverse en overdraagbare mogelijkheden
voor duurzame nieuwe bestaansvormen. Alleen digitale, omkeerbare toevoegingen aan
PR15; geen merge, fysieke proef, uitgave, geheimen of outreach. De letters C/Si/SiC/N
zijn architectuurlabels, geen bewezen bewuste materialen. De kop en octopusarmen
zijn vertrekpunten, geen verplicht eindmodel.

## 2. Veranderbare strategie
Vertrekpunt WORK_STATE_V06: leases en epochs werkten met gesynchroniseerde klokken,
maar klokreset en metadata-verlies waren open. RECOVERY_PROTOCOL_V01.md is vóór
evaluatie geschreven. Nieuwe wrapper: conservatieve klokranden met foutgrens1,
journal van klokwaarnemingen/geaccepteerde leases/intrekkingen, en volledige replay
op een tijdelijke instantie. De import vereist een extern vertrouwde actuele digest,
de verwachte vaste basis en intentie. Alleen een volledig gevalideerde kandidaat
wordt teruggegeven. Een oude geldige snapshot voldoet niet aan de actuele anchor.

Een hash ontdekt geen teruggerolde anchor en authenticeert geen bron. De aanroeper
moet een verse klokwaarneming voor elke beslisfase geven; deze module leest geen
echte klok en ontdekt geen fout buiten de aangenomen grens. Historie blijft behouden.
Een verse geldige versie kan herstellen; een permanent ingetrokken bron blijft dicht.

## 3. Actuele geverifieerde werkstaat
Werkbord OCTO-CORPUS/OCTO-AGENTS, evolutionaire horizon, private portfoliosynthese,
PR15, TRIAD_DIRECTION_V02.md, AUTONOMY_LAB.md en WORK_STATE_V06.json gelezen.
De oude kaart zegt nog voorstel-only; de recente expliciete opdracht geeft de
bevoegdheid voor de ontwikkelbranch. Geen private corpusinhoud gekopieerd. Dit is
geen herbeoordeling van alle ruwe corpusgesprekken. De actuele prototype- en
architectuurblobs zijn tegen de lokale bronkopie gehasht; biologische passports
zijn apart gelezen en worden niet gewijzigd.

Nieuw contextpunt: PR20 OctoSi is gemerged, head 482028bf3a8cac46cf06c0f85a24a34bf8c3f26b.
Dit zelfstandige prototype vervangt PR15 niet. De huidige numerieke lease-import
valideert geen OctoSi-export. Neumann, Evolution Engine en Steward houden hun eigen
implementatie-eigenaarschap. Main was bij aanvang d2d3130a0e5e42fdd939e3a1e787fc202eb336af;
dat is een wijziging door ander werk sinds vorige ronde, geen herstelopdracht.

Codecommit: 7ac05e9da5e3dc1781b8e3d42858835628699551.
59 lokale tests geslaagd; [GitHub-run 48801418326](https://github.com/ikbenra/WijSAmen-/actions/runs/48801418326)
completed/success op dezelfde commit, job150040138572. Log bevestigt 59 tests.
Tests omvatten JSON-retourconversie, offline verstreken tijd, behouden epochs en
intrekkingen, gewijzigde/truncated/oude snapshots, ontbrekende anchor, verkeerde
basis/intentie/foutgrens en ongeldige replay. Ook gezonde A-context en verse geldige
herstelversie blijven werken. Dit zijn deterministische contracttests, geen externe
beveiligingsaudit.

Artifact16530142252, octocorpus-recovery-v01, werkelijk gedownload.
ZIP SHA256 7c128dc79bd413dc44f636390f6f8b4b44007ee7fb74100239bb2274073afe74.
Rapport SHA256 be7bbcb533e1db380dcc50eb257961d476592274bb9a68bd6724674b9ffb6ad9.
Uitgepakte bytes exact gelijk aan lokaal; volledige uitvoer in RECOVERY_RESULT_V01.json.
Artifact verloopt op 10 januari 2027; git bewaart de nieuwe resultaatkopie.

### Nieuwe cohortproef
20 nieuwe seeds x32 continue waarnemingen =640 unieke inputs, 40 seed/configuratie-
cohorten met 6 of8 armen. Zelfde inputs en regels, geen leren, fit of selectie op
de uitkomst. Onafhankelijke basisreferentie schrijft dotproduct los uit.

| Controle | Onbeschermd/metadata weggelaten | Volledige conservatieve replay |
|---|---:|---:|
| Te late overlayacties bij -1/0/+1 klokafwijking | 5.500 | 0 |
| Gemiste nog geldige acties door vroege expiry | 5.500 | 11.000 |
| Verlopen acties na payloadimport met klokreset | 5.500 | 0 |
| Geaccepteerde lagere epochs na metadata-verlies | 280 | 0 |
| Geaccepteerde ingetrokken bronnen na metadata-verlies | 280 | 0 |

Noemers: 53.760 late en26.880 nog-geldige arm/input/tick/offset-combinaties;
8.960 restart-arm/input-combinaties en280 ontvangercontroles per metadataconditie.
Dit zijn afhankelijke herhalingen, niet zoveel onafhankelijke taken. Gezonde-
contextfouten en verse-herstelversiefouten zijn nul. Conservatieve tijd kost
beschikbaarheid; de dubbele gemiste-actietelling wordt niet verborgen achter een
veiligheidsscore. De metadata-omissiecontrole is een lege ontvanger met herstelde
klok, geen volledig payload-gelijke causale epochbenchmark. De bestaande aparte
epoch-aan/uit-unitproef blijft een nauwere controle van dat mechanisme.

Bewijsgrenzen: externe huidige anchor en begrensde verse klok zijn aannames.
Import/replay gebeurt in geheugen; geen OS-crash, atomische file/anchor-transactie,
live netwerk, tijdautoriteit, autorisatiesignatuur of systeemintegratie gemeten.
Geen energie gemeten of geschat; ticks zijn geen joules. Geen volledige vergelijking
van centrale/gedistribueerde/hybride taakkwaliteit bij gelijk budget. Het bekeken
cohort wordt regressiedata; nieuwe tuning vraagt een nieuw gereserveerd cohort.
Geen wetenschappelijk meta-leren, N-voordeel, nieuwe levensvorm of bewustzijn bewezen.

## 4. Historisch geheugen, biologie en overdracht
Vorige run47353102622/artifact15851286056 opnieuw opgehaald. ZIP-checksum
1b1c8ebff1921bd462349770ac8e2bf9445a7fde2b8d7dcf57d811861d9994a6 gecontroleerd;
uitgepakte bytes gelijk aan LEASE_RESULT_V01.json. Geen oud resultaat als nieuwe
meting gepresenteerd. Voorgangers blijven WORK_STATE_V06 en AUTONOMY_RUN_005.md.

Biologische primaire achtergrondbron: Birk et al., Cell (8 juni2023),
doi:10.1016/j.cell.2023.05.004, https://pubmed.ncbi.nlm.nih.gov/37295402/.
De brongebonden bevinding en de hypothetische overdracht staan apart in het protocol.
Omgevingsafhankelijkheid wordt hier klokafwijking/onderbreking; diversiteit zijn
verschillende basisregels en klokomstandigheden; herstel is gevalideerde voortzetting.
Dit blijft een softwareanalogie, geen biologisch checkpointmodel. Geen extra
OctoAgents-literatuur toegevoegd zonder concrete noodzakelijke ontwerpbeslissing.

Steward-handoff: bron/protocol=RECOVERY_PROTOCOL_V01.md; test=run48801418326 en
RECOVERY_RESULT_V01.json; werkstaat=WORK_STATE_V07.json; beperkingen hierboven.
Steward houdt het bord bij; geen extern bericht of parallelle implementatie gestart.

Ondubbelzinnig hervatpunt: declareer vóór de volgende proef één atomisch opslagcontract
voor eventlog plus actuele anchor. Injecteer afbreken vóór/na elke schrijffase op
nieuwe reserveseeds. Herstel moet exact de laatste bevestigde toestand geven of
expliciet weigeren; nooit een deels geschreven toestand als completed behandelen.
Toets de operationele beschikbaarheid van een verse tijd-/anchorbron afzonderlijk.
OctoSi-import blijft geparkeerd als eigen contract, niet stilzwijgend opgelost.
