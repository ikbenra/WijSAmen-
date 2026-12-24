# Arm–kop–arm intrekking: vooraf vastgelegd contract, 27 november 2026

Status: synthetische softwareproef; geen biologische of bewustzijnsclaim.
Voorganger: WORK_STATE_V04.json / AUTONOMY_RUN_003.md. Alleen toevoegingen;
bestaande bronbestanden en main blijven intact. Steward behoudt het werkbord
en PR17; deze eigenaar werkt uitsluitend aan PR15.

## Hypothese en falsificatie
Na overdracht C-arm -> kop -> andere armen kan een onveranderde bronversie
alle kopieën koppelen aan één intrekking. Zodra die intrekking is afgeleverd,
moet elke B-voorspelling exact gelijk zijn aan de onafhankelijke vaste basis.
Een enkele afwijking, heractivatie door een oud bericht, of verlies van een
onafhankelijke gezonde A-overlay falsifieert dit contract.

## Vast ontwerp vóór de eerste evaluatie
- Configuraties: C=2, Si=2, SiC_N=2 of 4; totaal 6 of 8 armen. De eerste
  C-arm is bron. Elke andere arm ontvangt dezelfde regel via de kop, met
  behoud van de oorspronkelijke overlay en bronversie. Alleen de parenthash
  wordt aangepast aan de lokale basis; inhoudelijke regeltransformatie is
  buiten scope.
- Bevroren invoer: OVERLAY_INPUT_V01.json. Geen optimizer, geen fit of selectie
  op uitkomsten. Bronregel (-1,-2,-1), drempel -1, context B. Gezonde context A
  heeft een zelfstandige bronregel (0,0,0), drempel 0.
- Nieuwe evaluatiestromen: seeds 47001..47020; per seed 64 uniforme continue
  observaties in [-0.5,1.5]^3. Alle condities krijgen exact dezelfde gevallen.
  Dit is een nieuw observeerbaar regressiecohort, geen externe blinde benchmark.
- Condities: (1) alleen lokale intrekking; (2) brongebonden intrekking met
  aflevering aan alle ontvangers; (3) ablatietak die bij transfer de bronversie
  vervangt door de lokale versie; (4) tijdelijk weggevallen aflevering naar
  één ontvanger, gevolgd door herstel. Geen conditie krijgt nieuwe training.
- Test de intrekking ook vóór de overlay arriveert, herhaalde intrekking,
  achterhaalde levering, verschillende lokale parents, ongewijzigde basishash
  en behoud van onafhankelijke overlays. Vergelijk gedrag met een afzonderlijk
  geschreven dotproduct-orakel, niet met de overlay-implementatie zelf.
- Succes: nul gedragsafwijkingen na volledige aflevering in conditie 2; nul
  geaccepteerde oude leveringen; gezonde A-overlay blijft werkzaam. Conditie
  1 en 3 moeten aantoonbaar achterblijvende effecten hebben. Conditie 4 moet
  ontbrekende aflevering zichtbaar maken en na herstel nul afwijkingen hebben.
  Rapporteer per seed/configuratie, zonder p-waarde over afhankelijke armen.

## Grenzen en herkomstkaart
Een gedeelde kop is hier een in-process berichtarchief, geen echte netwerklaag.
Geen tijd-, energie- of schaalbaarheidswinst volgt uit aantallen berichten.
Rapporteer berichtafleveringen als proxy; joules, hardwaremetingen en realistische
latency ontbreken. Intrekking is eventual: een geïsoleerde arm blijft oud gedrag
vertonen tot aflevering. Kop-uitval blokkeert nieuwe verspreiding; lokale basis
blijft beschikbaar, maar er is geen kopreplica, TTL of herstel na procescrash.
Hashes zijn geen authenticatie. Het contract veronderstelt eerlijke bronlabels;
kwaadwillig herlabelen of gekopieerde regels zonder herkomst blijft buiten scope.

Technisch resultaat: versiegebonden gedrag en afgeleverde intrekking.
Biologische feiten: deze proef onderzoekt geen soort, zenuwstelsel of RNA.
RNA-editing en semiautonome armen blijven ontwerpanalogieën; C/Si/SiC/N zijn
architectuurlabels. N/meta-leren, structurele groei, evolutionaire oorsprong en
subjectieve ervaring worden door deze proef niet getoetst. Bestaande biologische
passports blijven de bron en worden niet aangepast.

Hervatpunt na deze poort: expliciet begrensde geldigheid/lease bij kop-uitval
versus onbeperkt gecachte overlays; beoordeel herstel én verloren nuttig gedrag.
