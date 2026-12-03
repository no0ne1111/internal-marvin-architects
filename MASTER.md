# Arkitektur Databas — MASTER

## Designbaslinje 01
Godkänd riktning: koncept 04 / contemporary. Modern minimalism, ljust standardläge och valbart mörkt läge, diskreta kontraster, rundade hörn, central sökning, vänsternavigation och utfällbar uppdateringspanel. Arbetsnamn i gränssnittet: marvin / internal. Exakta studiotypsnitt, logotyp och Tabler-ikoner återstår att verifiera/införa. Ändra inte designriktning utan godkännande.

## Projektkrav
- Webbaserad drift via GitHub Pages; ingen lokal server eller installation krävs.
- Avsedd adress: internal.marvinpalmgren.com, DNS via Squarespace.
- Endast aktuella och tillämpliga regler i standardsökning. Separera kommande och upphävda regler; bevara framtida ändringshistorik. Kontrollera övergångsbestämmelser och originalkällor.
- Boverkets API och aktuella vägledningar prioriteras. Liveåtkomst verifierad. Schemalagd synkronisering var sjätte timme via GitHub Actions; publicering ännu ej verifierad.
- Smart sökning och tydliga källhänvisningar. AI får inte hitta på krav.
- Kommunala dokument och licensierade källor utreds senare.
- Repository och planerad GitHub Pages-webbplats är publika. Inga privata projekthandlingar, hemligheter eller licensierat material får publiceras. Privat åtkomst kräver separat lösning.

## Status
- Designbaslinje 01: oförändrad övergripande layout. Inre fokusram i sökfältet borttagen.
- API-test godkänt; importtest 11/11 regelområden, inklusive fem kommande ändringar (2026-12-03).
- Pass 02: scripts/build_bfs.py bygger separat katalog, sökindex och rådata per regelområde. index.html läser dessa i stället för exempelposter. BFS sync and publish körs vid ändring, manuellt och var sjätte timme; kräver Pages Source: GitHub Actions. Publicering ej verifierad.
- Fasta elva regelområden: nya grundförfattningar och ersatta familjer kräver ännu manuell omfattningskontroll. Övergångsbestämmelser, rättelser och korrekt juridisk tillämplighet måste granskas. Figurer, tabeller och full formatering är sparade i rådata men visas ännu inte komplett i läsvyn. Versionshistorik och ändringsnotiser utöver kommande författningar återstår. Sökning är fritext, inte AI.
- Datamängd äldre än 24 timmar eller med passerat ikraftträdandedatum för kommande ändring blockeras i gränssnittet.
- GitHub Pages tidigare branch-publicering verifierad av användaren; egen domän ej verifierad. Nästa steg: byt Pages-källa, kör BFS sync and publish och verifiera data och sökning i publicerad sida.
- Ej produktionsklar för projektering. Originalförfattningar är rättsligt styrande.

## Startsida – UX-justering
- Startsidan visar endast centrerad rubrik, sökfält och snabbknappar när sökfältet är tomt. Regelområden finns kvar i Regelverk/Boverket BFS. Sökresultat visas vid inmatning; befintlig söklogik och databasintegration behålls.

- Ta bort ordmärket i sidomenyn och upprepad sidrubrik i huvudytans övre vänstra hörn. Aktiv sida identifieras genom befintlig markering i sidomenyn; knapparna i övre högra hörnet behålls.
