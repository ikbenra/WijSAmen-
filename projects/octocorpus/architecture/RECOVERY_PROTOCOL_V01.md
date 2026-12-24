# Klok-/herstartcontract — 11 december 2026, vóór evaluatie

## Vaste intentie en randvoorwaarden
Voortbouwen op WORK_STATE_V06 en EVOLUTION-20261203, uitsluitend digitale,
omkeerbare toevoegingen aan PR15. Main, biologische passports en OctoSi PR20
blijven intact. C2/Si2/SiC_N2 of4 zijn architectuurlabels, geen levensclaim.

## Veranderbare strategie
Hypothese: conservatieve klokranden plus volledige replay van geaccepteerde
lease-/intrekkingsevents behouden expiry, epochs en bronintrekkingen na herstart.
Een extern vertrouwde actuele digest en vaste intentie/basis binden de import.
Zonder die actuele anchor wordt import geweigerd. Hashes bieden integriteit,
geen authenticatie en geen ontdekking van rollback als de anchor zelf terugrolt.

Observeer lokale tijd L met vooraf bekende foutgrens e=1: echte tijd ligt binnen
[L-e,L+e]. Voorspelling gebruikt max(vorige bovengrens,L+e); nieuwe uitgifte wordt
alleen toegelaten als issued_at <= L-e, naast bestaande expiry/epochcontroles.
De foutgrens en een klok die offline tijd omvat zijn aannames, geen gemeten feit.
De journal bevat klokstappen, geaccepteerde leaseberichten en bronintrekkingen.
Import valideert alle events in een tijdelijke instantie vóór teruggave. Een
onvolledig of gewijzigd bestand, verkeerde basis/intentie of oude digest faalt.
Dit is een import/replaycontract, nog geen atomische schijfopslag of crashservice.

Vaste nieuwe seeds 87001..87020, 32 continue inputs [-0.5,1.5]^3, C2/Si2/SiC_N2/4.
Geen optimizer of parameterkeuze. Zelfde gevallen per conditie. Lease verloopt op
tick5; test echte ticks4/5/6 met afwijking -1/0/+1. Vergelijk ongewijzigde LeaseArm
met conservatieve wrapper: tel te late acties (t>=5) én gemiste geldige acties
(t<5), los van de onafhankelijk uitgeschreven basisreferentie.

Herstart op echte tick6: vergelijk import met alleen payloads en klokreset naar0
tegen volledige geankerde replay, plus ablatie met klokherstel maar zonder
epoch-watermark. Verifieer vier afzonderlijke invarianten: expiry, weigering van
nog geldige lagere epochs, permanente intrekking, behoud van gezonde onafhankelijke
A-versie. De lagere-epochcontrole gebruikt een nieuwere B-regel en een oude B-regel
met lange lease om expiry niet als alternatieve verklaring te laten gelden.
Meet ook verse geldige herstelinvoer. Test adversarieel: gewijzigde inhoud,
staarttruncatie, geldig maar oud snapshot, verkeerde basis/intentie en ontbrekende
anchor. Nul geaccepteerde ongeldige imports en nul herleefde verlopen/introkken
effecten vereist. Negatieve controles moeten het defect zichtbaar maken.

## Actuele werkstaat en grenzen
Geen echte netwerklaag, onafhankelijke tijdautoriteit, autorisatiesignatuur,
atomische checkpoint/anchor-transactie of OS-crashinjectie. Bij buiten-de-grens
klokfout vervalt de garantie. Diversiteit betreft verschillende basisregels en
klokomstandigheden; er is geen bewezen diversiteitsvoordeel. Ticks zijn geen
energie. Geobserveerde cohorten worden regressiedata, geen nieuwe blinde test.

## Historisch geheugen en biologische verbinding
Birk et al., Cell (8 juni 2023), doi:10.1016/j.cell.2023.05.004,
https://pubmed.ncbi.nlm.nih.gov/37295402/ (peer-reviewed primaire achtergrondbron).
Bij Octopus bimaculoides verandert temperatuurafhankelijke RNA-recodering de
werking van onderzochte neurale eiwitten. Dat motiveert contextafhankelijke
variatie; het bewijst geen checkpointmechanisme. Technische hypothese: een vaste
basis met tijdelijke varianten kan herstel onder veranderende omstandigheden
ondersteunen, mits ook na herstart de geldigheidsgrens behouden blijft.
Omgeving=klokfout/onderbreking; diversiteit=verschillende lokale basisregels;
herstel=gevalideerde replay plus nieuwe geldige versie. Octopus is vertrekpunt.

Hervatpunt: atomische opslag van eventlog én actuele anchor, met afgebroken
schrijftransacties; OctoSi-import blijft een apart projectcontract en wordt niet
stilzwijgend door deze numerieke leaseproef gevalideerd.
