# Leaseproef — vooraf vastgelegd, 4 december 2026

## Vaste intentie en randvoorwaarden
EVOLUTION-20261203: onderzoek overdraagbare, diverse en herstelbare mogelijkheden
voor duurzame nieuwe bestaansvormen. Alleen digitale contractproeven op PR15;
main en bestaande bestanden intact. Geen leven, materiaalbewustzijn of biologische
werking aangetoond. Octopus is vertrekpunt, geen verplicht eindmodel.

## Veranderbare strategie
Hypothese: een onverlengbare deadline per bericht begrenst oud overlaygedrag bij
kopuitval, ten koste van nuttige beschikbaarheid bij onschuldige vertraging.
Nieuwe lease: transfer + writer_epoch + issued_at + lease_expires_at.
Lokale logical_clock is strikt monotoon; geldigheid issued_at <= now < expiry.
Een identiek bericht kan zijn deadline niet via replay verlengen. Een lager epoch
wordt geweigerd zodra een hoger epoch voor dezelfde bronbasis/context is gezien.
Zelfde epoch met ander bericht wordt geweigerd. Expiry verwijdert geen geschiedenis;
een nieuw epoch kan geldig gedrag opnieuw beschikbaar maken. Intrekking is permanent.
rejection_reason onderscheidt expired/future/stale_epoch/epoch_conflict/retired.

Vooraf gekozen vergelijking: unlimited, lease 2 ticks, lease 5 ticks, mixed
(C=2, Si=5, SiC_N afwisselend 2/5). Geen selectie van winnaar of leren op scores.
Configuraties: C2/Si2/SiC_N2 of4. Seeds 67001..67020, 32 uniforme waarnemingen
[-0.5,1.5]^3 per seed; vooraf apart gereserveerd. Dezelfde gevallen en berichten
voor alle strategieën. Tick 0..16; kop publiceert elke tick behalve 3..9, wanneer
de oude B-regel ongewenst is geworden. Gewenste overlay actief op 0..2 en 10..16.
Vertraging per bericht/ontvanger uniform 0..3 ticks, gedeeld tussen strategieën.
Nieuwe epoch per uitgifte. Bronregel (-1,-2,-1), drempel -1; onafhankelijke
basisreferentie schrijft dotproduct los uit. Gezonde A-overlay heeft aparte
bron en lange lease. Meet restafwijkingen 3..9, gemiste nuttige acties op de
andere ticks, per-arm resterende duur, en herstel na verse ontvangst.

Falsificatie: verlopen bericht werkt nog; replay verlengt geldigheid; lager epoch
overschrijft hoger; gezonde A-versie verdwijnt; basis verandert; verse geldige
herstelversie werkt niet. Verifieer deze invarianten met aparte tests en een
ablatie zonder epochcontrole. Geen prestatiedrempel voor mixed: diversiteit is
een experimentele variabele, geen verondersteld voordeel.

## Actuele werkstaat
Vertrek: WORK_STATE_V05.json; vorige transfer-CI en artifact blijven historisch
bewijs. Lokale klok is betrouwbaar en gelijk gesynchroniseerd in deze simulator.
Geen clock-skew, echte netwerklaag, authenticatie, duurzame crashreplay, N-ablaties,
meta-leren of structurele groei. Tokens/berichten/ticks zijn geen joules.

## Historisch geheugen en biologische herkomst
Birk et al., Cell 186 (8 juni 2023), doi:10.1016/j.cell.2023.05.004,
https://pmc.ncbi.nlm.nih.gov/articles/PMC10445230/ — peer-reviewed primaire studie.
Octopus bimaculoides: temperatuuracclimatie 13/22 °C, zenuwweefsel-RNA-analyse
en functionele eiwitproeven; temperatuurafhankelijke RNA-recodering aangetoond.
Dit ondersteunt omgevingsafhankelijke functionele variatie. Het bewijst geen
softwarelease, technische levensvatbaarheid of langetermijnevolutie.
Onze hypothese: contextgebonden varianten met een stabiele terugvalbasis kunnen
herstel mogelijk maken; verschillende geldigheidsduren kunnen verschillende
omgevingen verdragen. De proef test alleen beschikbaarheid/restgedrag bij
communicatievertraging, geen selectievoordeel in biologische populaties.

Hervatpunt: na deze poort onafhankelijke klokafwijking en crash/replay toetsen;
oude resultaten worden regressiedata, nieuwe parameters vereisen nieuwe holdout.
