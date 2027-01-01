# Reconciliatiecontract — 1 januari 2027, vóór evaluatie

## Vaste intentie en randvoorwaarden
WORK_STATE_V08, TRIAD_DIRECTION_V02 en EVOLUTION-20261203 blijven vertrekpunt.
Digitale, omkeerbare toevoegingen aan PR15; main en historische bestanden intact.
Geen fysieke actie, outreach, uitgave of bewustzijnsclaim. C2/Si2/SiC_N2 of4 zijn labels.

## Veranderbare strategie
Hypothese: een opdracht-ID gebonden aan volledige payload en verwachte vorige
receipt maakt herhaalde statusvragen na verloren bevestiging bruikbaar zonder
de opdracht opnieuw uit te voeren. Een statusvraag schrijft niets.
De bestaande store bewaart een wrapper met opdracht-ID, parent en payload.
Reconciliatie verifieert de keten, zoekt precies één overeenkomst en controleert
dat de opgegeven parent ook de werkelijke ketenparent is. Een dubbel ID, afwijkende
inhoud of parent faalt. Geen automatische retry van effecten of nieuwe commits.

Statussen: recorded_unconfirmed (gevonden op geobserveerd einde, zonder onafhankelijk
actueel eindpunt), confirmed_current (gevonden én einde gelijk aan extern verwacht
eindpunt), recorded_superseded (historische overeenkomst, latere generatie aanwezig),
not_found_unconfirmed (ontbreekt; geen bewijs dat de opdracht nooit plaatsvond).
Een oude receipt alleen kan geen nieuwe actueelheid bewijzen. Bij een bekend
onafhankelijk eindpunt moet ook een intern geldige afgekorte keten worden geweigerd.
Zonder die eindmarker blijft volledigheid onbekend; dit wordt geen successtatus.

Vaste nieuwe seeds157001..157020, C2/Si2/SiC_N2 of4:40 bundels,16 continue inputs
per seed. Geen fit of parameterselectie. Per bundel commit een basis en onderbreek
de opvolger in een kindproces na manifest-link en na directory-fsync, vóór return.
Elke verloren bevestiging: bestaande strict recover met oude receipt vergelijken
met drie identieke read-only statusvragen in verse processen. Vergelijk bestandbytes
en bestandsnamen vóór/na. Reconstructie moet steeds dezelfde kandidaatreceipt en
exacte bundel aanwijzen, met nul confirmed_current zonder externe eindmarker.
Na schone commit moet de juiste eindmarker confirmed_current opleveren. Voeg een
opvolger toe: de historische aanvraag wordt superseded. Test ander payload/parent,
duplicaat ID en weglaten van laatste geldige commit met intacte eerdere keten.

## Actuele werkstaat en grenzen
Veronderstelt vertrouwde lokale POSIX-opslag en foutgrenzen van vorige klokproef.
Geen authenticatie, veilige externe markeropslag, powercut of remote consensus.
S_LOCK geeft een consistent lokaal leesvenster, geen bewijs tegen volledige
filesystemrollback. Onafhankelijke eindmarker is een expliciete afhankelijkheid.
Geen taak-/energie- of snelheidsclaim; herhaalde numerieke armen zijn gecorreleerd.
Geen effecten opnieuw uitgevoerd. Bekeken cohort wordt regressiedata.

## Historisch geheugen en biologische verbinding
Birk et al., Cell (8 juni2023), doi:10.1016/j.cell.2023.05.004, beschrijft
temperatuurafhankelijke RNA-recodering en neurale eiwitfuncties bij Octopus bimaculoides.
Dat is primaire biologische achtergrond. Softwareherstel is onze hypothese:
veranderlijke lokale varianten moeten een herleidbare vaste basis behouden.
Omgeving=verloren bevestiging; diversiteit=verschillende lokale basisregels;
herstel=dezelfde opgeslagen opdracht herkennen zonder nieuwe uitvoering.
Geen biologisch checkpointmechanisme of technisch diversiteitsvoordeel bewezen.

Steward-verbinding: dezelfde voorgestelde volledigheidstoets als het onafhankelijke
verwachte einde in Neumann, uitgevoerd in het eigen OctoCorpus-formaat. Geen integratie
of overname van Neumann-code. Volgende stap: onafhankelijke eindmarker duurzaam
overdragen met expliciete bevoegdheid en test van verloren/teruggezette marker.
