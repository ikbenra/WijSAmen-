# OctoAgents — compacte selectie, 27 november 2026
Venster: sinds 20 november. Twee relevante primaire preprints; niet uitgevoerd
of onafhankelijk gerepliceerd in deze ronde. Hoofdkeuze: bronafhankelijkheden
behouden bij geheugenoverdracht, met gedragsmatige intrekking als meetcontract.

## 1. MIMPA: succesvolle samenwerking kan besmet geheugen nalaten
[When Successful Collaboration Becomes an Attack Surface: Insider Memory
Poisoning in Multi-Agent Systems](https://arxiv.org/abs/2611.31307v1).
Jihyung Ahn, Buru Chang. Publicatie/versie: 22 november 2026, v1;
preprint, geen peer review vastgesteld.

Benchmarkbewijs, middelsterk: drie benchmarks, twee modelbackbones, ablaties;
één run per conditie. Een legitieme deelnemer kan verkeerde informatie in een
geslaagde samenwerking laten opslaan. Op TruthfulQA daalt nauwkeurigheid van
83% naar 16% met basisgeheugen; hiërarchisch geheugen helpt maar voorkomt het
probleem niet. Gedeeld geheugen kan dus gecorreleerde fouten verspreiden.
Doelgerichte aanvaller kent toekomstige taak; externe generalisatie en onafhankelijke
replicatie ontbreken. Geen centrale/decentrale coördinatievergelijking of
uitval/herstelmeting. Hardware, calls en tokens zijn beschreven; gemeten én
geschatte joules ontbreken. Verschillende geheugens hebben geen aangetoonde
gelijke totale rekenkosten.

**Eén toetsbare implicatie:** vergelijk opslag op basis van alleen taaksucces
met brongebonden toelating/intrekking bij dezelfde gevallen, retrievallimiet en
tokenlimiet; meet foutieve doelantwoorden én behoud van correcte schone antwoorden.
De OctoCorpus-overdracht blijft hypothetisch: onze numerieke kopieproef bewijst
geen bescherming tegen semantische geheugenvergiftiging.

## 2. AEP: selectieve verbindingen met lokaal opgebouwde bewijshistorie
[AEP: Towards Trustworthy Agent Communication, Networking, and
Collaboration](https://arxiv.org/abs/2611.29598v1).
Yuhao Wang, Shengfang Zhai, Xinyu Zhou, Guanghao Jin, Wenjie Qu, Huichi Zhou,
Hao Liu, Jiaheng Zhang, Jun Wang, Linyi Yang.
Publicatie/versie: 22 november 2026, v1; preprint, geen peer review vastgesteld.

Bewijs voorlopig: theorie onder expliciete aannames plus auteursbenchmark met
4/16/64 agenten en gesimuleerde transportfouten. Lokale selectie en afgeschermde
contextuitwisseling worden vergeleken met A2A/broadcast en protocolimplementaties.
Een ablatietabel geeft 97,9 versus 98,3 taakscore en 3,5k versus 4,5k tokens
met/zonder asset exchange. Dit is een kwaliteit–kostenafweging, geen energiewinst.
LLM-beoordelaar, beperkte taken en ontbrekende onafhankelijke replicatie beperken
de bewijskracht. Geen sluitende centrale/hybride/decentrale vergelijking bij gelijk
totaalbudget; geen directe of geschatte joules. Volledige single-point-of-failure-
analyse en herstelgaranties ontbreken; simulatie bewijst geen fysieke robuustheid.

**Eén toetsbare implicatie:** vergelijk top-2-selectie met broadcast bij dezelfde
taakstroom en totale modelaanroeplimiet; meet correct afgeronde taken en bytes
per taak, ook bij vooraf gekozen 10% uitval van agenten.

## Vergelijkingsgrens
| Coördinatie | Beschikbaar bewijs | Kwaliteit/communicatie | Energie | Uitval/herstel |
|---|---|---|---|---|
| Centraal | Geen passende centrale comparator in deze selectie | Rangorde onbekend bij gelijk budget | Onbekend | Geen vergelijkende coördinator-uitvalmeting |
| Gedistribueerd/lokale selectie | AEP-auteurssimulatie | Taakscore en tokens; werkelijk gebruik verschilt | Onbekend; tokens zijn proxy | Fouten gesimuleerd; geen fysieke herstelgarantie |
| Hybride gedeeld geheugen | MIMPA; afzonderlijk onze numerieke proef | Geheugen kan gemeenschappelijke foutbron worden | Onbekend | Onze kop is single point voor nieuwe intrekkingen; offline ontvanger houdt oud gedrag tot aflevering |

Geen bron bewijst een algemene winnaar bij gelijke taken en gelijke rekenbudgetten.
Communicatieproxies zijn geen metingen van systeemenergie. Biologische mechanismen
zijn in deze selectie niet onderzocht; een biologische overeenkomst bewijst geen
technisch voordeel. De enige inhoudelijke brug is bronbehoud bij geheugentransfer;
nieuwe routingimplementatie en aanvallertests blijven geparkeerde voorstellen.
