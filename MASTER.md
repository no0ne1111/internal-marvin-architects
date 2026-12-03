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


## UX-pass – sökning och läsvy
- Enter och sökknappen startar sökningen; ingen automatisk sökning vid varje tangenttryck. Töm sökfältet för att återgå till startsidan.
- Gruppera sökresultat efter regelområde/BFS; sortera grupper och träffar efter heuristisk relevans. Visa ämnesrubrik, kapitel, paragraf och informationstyp, inte regeltext i träfflistan. Grupper kan fällas ut.
- Läsning: kortare rubriker, paragrafhänvisningar, tydligare stycken, listor och HTML-tabeller där källan har strukturerad HTML; säker HTML-sanering vid import. Figurer och formler som inte kan återges korrekt hänvisas till originalet. Bibehåll originalkällor och rättslig ansvarsmarkering.
- TLDR är ett separat förenklat stöd, helst kort punktform med krav, villkor och undantag. Faktisk regeltext ska kunna öppnas. Sex manuellt källkontrollerade pilotbeskrivningar (tillgänglighet och taksäkerhet), visas enbart vid exakt normaliserad textmatch, grundversion och inga registrerade rättelser. Ingen AI-generering eller fullständig sammanfattningstäckning ännu. Vid mismatch visas originalet utan TLDR. För övriga regler visas regeltexten direkt.
- scripts/test_ux.cjs kör kod- och datatester före publicering. Visuell webbläsarverifiering återstår.
- Framtida funktion: måttsatta, tekniska diagram där det är pedagogiskt lämpligt (t.ex. dörrpassager, vändmått, ramper, hygienrum och trappor). Skilj bindande mått från exempel på lösningar; varje diagram ska ha paragrafhänvisning, villkor, källa och versionskoppling. Dölj/invalidera vid ändrad lydelse; inga antagna mått. Utred återanvändning av Boverkets egna illustrationer och användningsvillkor först.

- Sökresultatens kategorier: inga separeringslinjer; 4 px mellan grupper och befintlig rundad hover-markering.

- Regelvyns tillbaka-knapp: diskret vänsterställd pil och texten Tillbaka, utan horisontell padding; linjerar med innehållets vänsterkant.

- Officiell BFS-hierarki: sökresultat grupperas per regelområde, sedan kapitel och underrubrik i källans ordning. Visa paragrafnummer och endast källmatchade beskrivande titlar när sådana finns. Full författning visas sammanhängande under källans rubriker med numrerade paragrafer, utan upprepade ämnesrubriker eller enskilda kort. TLDR finns separat i paragrafvyn. Referens: BFS 2024:13, 1 kap. Kontroll, 10–14 §§.


## Förenklad navigation, områdessökning och källor
- Ersätter tidigare sökresultatstruktur: en klickbar rad per regelområde. Ingen upprepning av kapitel eller enskilda paragrafnummer i träfflistan. Textträffar räknas per matchande textavsnitt; rubrik/referensträff utan textmatch visas separat.
- Dropdown Alla regelverk i sökfältet begränsar sökning och kan även användas för att öppna ett regelområde utan sökord. Sökning på bostad/bostäder stöder vanliga singular- och pluralformer.
- Hela författningen visas i officiell kapitel- och paragrafordning vid öppning från sökresultat. Sökord markeras i text och rubriker med diskret kontrast och nästa träff-navigering. TLDR-piloter kvarstår.
- Endast Sök och Sparat i huvudnavigationen; ta bort Regelverk, Bibliotek, Boverket/BFS och Vägledningar som separata sidor. Temaval och övriga kontroller behålls.
- Varje paragraf, även i TLDR-vyn, har lokal källhänvisning med BFS-nummer, kapitel, paragraf och klickbar länk till original-PDF från importerad metadata. Om ändringsförfattningar finns länkas även dessa; länkningen gäller författningsfamiljen, inte verifierad ändringsproveniens per paragraf. Exakt PDF-sida/ankare återstår att verifiera.

- Läsbarhetspass: separat neutral färghierarki för regeltext, rubriker, paragrafnummer och källor i båda teman. Paragrafnummer i vänsterkolumn, konsekvent textkolumn, hängande indrag för numrerade textstycken, tydligare kapitel- och ämnesavstånd. Ändrar inte regeltexternas lydelse.
- Sökfältet behåller centrerad position vid val av kategori på startsidan. Resultat visas först vid Enter, sökknapp eller snabbknapp. En kategori kan sökas utan fritext. Filterändringar efter genomförd sökning uppdaterar resultatet direkt.

- Sökfältet innehåller enbart textinmatning och sökknapp. Ta bort Alla regelverk. Kategorifiltret Filtrera visas först tillsammans med sökresultaten, inte på startsidan. Detta ersätter tidigare kategorival i själva sökfältet. Sök på regelområdets namn eller BFS-nummer för att öppna ett regelområde.

- Kompakt sökfält på en rad: sökknappen vertikalt centrerad till höger om textinmatningen, bibehållen bredd och rundning. Total höjd 55 px.

- När en författning öppnas från sökresultat, scrolla direkt till första markerade sökträffen i källans ordning. Om ingen textmarkering finns, visa dokumentets början. Behåll tidigare Tillbaka-navigering och nästa träff.

- Sökblocket har samma viewportbaserade centrerade position även efter genomförd sökning; resultat växer nedåt utan att påverka sökblockets position. Rubrik och snabbknappar behåller sin centrering. Tillbaka-knappen i regelvyn förstoras till 44 px klickhöjd, 22 px ikon och 15 px text, vänsterställd som tidigare.

- Favoriter ersätter Sparat. Bokmärkesikoner vid kapitel, underrubriker och enskilda paragrafer sparar avgränsade delar; hela författningar kan fortfarande sparas. Äldre bokmärken i lokal lagring bevaras. Favoriter återöppnar aktuell lydelse av den valda delen; om rubrikvägen ändras och delen inte längre kan identifieras visas den som otillgänglig. Lokal lagring, ingen synk mellan webbläsare.
- Sökning tolererar accenter (entre/entré) men bevarar skillnaden mellan a/å/ä och o/ö. Samma normalisering används för träffar, relevans och markeringar. Klickbara Menade du-förslag baseras på ord i BFS-korpusen, med avstånd för insättning, borttagning, ersättning och transposition; inga automatiska rättelser. Begränsad stavfelsmodell, inte semantisk AI-sökning.
- Rubrikernas aktuella sökträff har samma diskreta markering som vanlig sökträff, utan extra kontur.

- Tillbaka-knappen: större fristående pil direkt före huvudtiteln på samma rad, utan textetikett. Klickyta 44 × 44 px, ikon 26 px, tillgängligt namn Tillbaka. Detta ersätter tidigare placering ovanför rubriken.

- Varje öppnat regelområde och favoritdel har egen sökruta inom den visade texten, med sticky placering så den är tillgänglig vid scroll. Globalt sökord fylls i vid öppning från resultat; lokalt sökord ändrar inte den globala sökningen. Enter/sökknapp markerar nya träffar och går till första; nästa träff navigerar vidare. Töm fältet för att rensa markeringar. Accenttolerans är gemensam. Stavningsförslag prioriterar omkastning av intilliggande bokstäver vid lika avstånd för att åtgärda tidigare testfel.

## Kapitel, återställning och renare läsvy
- Tillbaka-pilen ligger i vänstermarginalen utanför textkolumnen, vertikalt centrerad mot huvudtiteln. Huvudtiteln behåller samma vänsterlinje som metadata och brödtext; responsivt marginalutrymme på mindre skärmar.
- Kapitel visas som utfällbara sektioner, stängda som standard. Sökning öppnar endast kapitel med markeringar och scrollar till första träffen; alla övriga kan öppnas manuellt. Lokala sökrutan söker inom visad författning eller avgränsad favorit. Direktöppnad kapitel-/avsnittsfavorit visas utvecklad utan sökord.
- Omladdning i samma flik återställer vy, globalt och lokalt sökord, filter, dokument/favorit, öppna kapitel, aktuell markering och scrollposition genom sessionStorage. Saknade eller inaktuella källdata får inte visas; återgår vid saknat dokument till sök/favoritvyn.
- Generell information om API-kopia, rättskällor och TLDR flyttas till informationsikon i övre högra hörnet intill notiser. Ingen generell juridisk banner i dokument eller sidfot. Källhänvisningar, faktisk felstatus, uppgifter om rättelseblad och platshållare för saknat originalmaterial bevaras.

## Utfällbara avsnitt och favoritstjärnor
- Kapitel och underliggande ämnesrubriker är individuellt utfällbara. Global och lokal sökning öppnar automatiskt endast grupper med sökmarkeringar i rubriken eller underliggande regeltext; övriga avsnitt kan öppnas manuellt. Samtliga paragrafer inom ett öppnat avsnitt finns kvar i originalordning. Favoritvyer öppnas utvecklade utan sökord.
- Favoritkontroller använder stjärnikon istället för bokmärke. Kapitel, ämnesrubriker och paragrafer får en stjärna i vänstermarginalen utanför textkolumnen, vertikalt i linje med respektive rubrik eller paragrafnummer. Tom stjärna = ej favorit, fylld = favorit. Paragrafernas tidigare favoritknapp under brödtext/TLDR tas bort. Befintliga favoritnycklar och lokal lagring bevaras.
- Omladdning sparar även individuellt öppnade ämnesavsnitt, utöver kapitel och tidigare vyinställningar.

- Ta bort Filtrera från sökresultaten, inklusive filterlogik och sparat filterval. Alla matchande regelområden visas; lokal sökning inom författning behålls.
- Ta bort informationsikonen och dess panel. Flytta Utseende från sidomenyn till ikonraden i övre högra hörnet, före notisklockan, som enbart solikon. Befintligt temaval och sparad inställning behålls. Detta ersätter tidigare beslut om informationspanelen och kategorifiltret.

- Dokumenthierarki: kapitel behåller ursprunglig vänsterlinje. Sektioner indenteras 24 px per nivå och paragrafer ytterligare en nivå (max tre steg), med 16/12 px steg på mindre skärmar. Stjärnorna behåller gemensam vänstermarginal oberoende av textindrag. Kapitel-/sektionsstjärnor centreras mot den faktiska rubrikradens höjd; paragrafstjärnor mot första textraden. Favoritklick ska inte expandera eller kollapsa sektionen.

- Test av paragrafkort: varje numrerad paragraf i dokumentvyn får en diskret bakgrund (#282828 mörkt, #f6f6f5 ljust), 10 px rundning, 14 px vertikal padding och 10 px mellanrum. Kortet följer hierarkins indrag; favoritstjärnan ligger kvar i den gemensamma vänstermarginalen och centreras mot första raden. Kapitel, sektionsrubriker och ingress får inga kort. Ingen ändring av regeltext eller söklogik.

- Favoritstjärnor följer nu respektive kapitelrubrik, sektionsrubrik och paragrafnummer med samma avstånd (10 px från knappens kant på desktop). Detta ersätter gemensam vänstermarginal för stjärnorna. Samtliga stjärnor i dokumentvyn, även sparade, visas endast vid hover över respektive rad/kort eller tangentbordsfokus. Touch-enheter behåller synliga kontroller. Ingen ändring av favoritdata eller dokumenthierarki.

- Favoritstjärnor är åter permanent synliga. Hover ändrar endast ikonens färg/kontrast, utan bakgrundsplatta. Befintliga individuella textindrag, stjärnornas placering och favoritfunktion behålls. Ersätter tidigare hover-only-beslut.

- TLDR visas utfällbart direkt i paragrafkortet under originaltexten, inte som en separat sida. Samma diskreta färg, storlek (11 px) och radavstånd som Källa. 28 px avstånd från regeltexten till första metadataraden, 12 px mellan TLDR och Källa. Öppnade TLDR sparas vid omladdning. Källkontroll och befintligt sammanfattningsunderlag oförändrade.
- Tillbaka återställer sök-/favoritlistans tidigare scrollposition efter att listan renderats, utan att nollställa sökordet. Intern navigering inom dokumentet skriver inte över listans sparade scrollposition.
- Paragrafstjärnan positioneras från kortets yttre vänsterkant, inte från paragrafnumrets textkant. Samma 10 px avstånd från knappens kant på desktop som för kapitel-/sektionsrubriker. Stjärnan centreras fortfarande mot paragrafens första textrad. Detta ersätter tidigare textbaserad placering för kort.


## Källtrohetsgranskning 2026-12-03
- Granskat samtliga 11 familjer i publicerad datamängd: 819 API-textavsnitt och 6244 källblock. Kontroll av samtliga avsnitt mot rådata, inklusive textordning, fotnoter, rubriker, listpunkter, celler, rad-/kolumnspann och originalbilder. Rådata bevaras oförändrad.
- Återställ 50 strukturerade tabeller, 16 originalbilder (7 formler, 9 figurer/kartor), 9 avdelningsrubriker. Originalbilder återges utan omritning, med originalformat och öppning i full storlek.
- BFS 2024:4 och BFS 2024:7 kompletteras med versionsspecifika ingresser och ikraftträdande-/övergångsbestämmelser som saknas i den konsoliderade versionen. Totalt 825 avsnitt. Exakta PDF-källor och sidnummer för PDF-kompletteringar. 13 officiella PDF-filer, 177 sidor, jämförda maskinellt med respektive original-API-version samt visuell jämförelse av originalbilder/formler. Skillnader i upprepade tabellhuvuden, avstavningar och en kontextuell kapitelrubrik redovisas som layout-/strukturskillnader, inte saknad regeltext.
- Återställ 8 saknade bindestreck i SS-EN-beteckningar i 6 allmänna råd i BFS 2024:7, i den verifierade lydelsen t.o.m. BFS 2025:10. Käll-PDF s. 3, 14, 15, 16. Rådata ändras inte; exakt verifierade korrigeringar loggas med källproveniens, och visas i sökindex/läsvy. Ändrad källversion eller avvikande text kräver ny granskning.
- Första sökträffen scrollar till paragrafkortets början i stället för till ett ord mitt i texten.
- scripts/audit_bfs.py körs vid varje publicering. Bygget stoppas vid avvikelse eller okänt innehåll; scripts/test_ux.cjs kontrollerar att originalfigurer och tabeller når läsvyn. Separat audit-workflow hämtar PDF-originalen för oberoende granskning. Källkontrollen är inte en garanti att alla svenska regler utanför de elva avgränsade familjerna finns med; nya författningar, rättelseblad, framtida lydelser och ändrad PDF/API-struktur kräver fortsatt bevakning/granskning.

## Nästa fas: arkitektdiagram (förslag, ej godkänd design)
- Behåll officiella figurer, kartor och formler som originalmaterial. Egna diagram ska vara en separat, tydligt märkt förklarande illustration kopplad till exakt BFS-version, paragraf och källunderlag.
- Pröva ett enhetligt vektorbaserat SVG-system med plan, sektion, måttsättning, symboler och ljus/mörk återgivning. Endast uttryckliga kravmått märks som krav; exempelgeometri och rekommendationer skiljs från bindande krav. Ingen automatisk dimensionering eller generering av nya krav.
- Första förslag på pilot: ramp i sektion, dörrpassage i plan, trappa i sektion. Varje diagram behöver verifieras mot regeltext och eventuell vägledning, inklusive rättigheter för externa bilder. Ingen ny diagramfunktion är implementerad i denna pass.

## Slutkontroll och låst källbaseline – 2026-12-03
- Källbaseline: 751440cd6b314603b7a02540a73c7fbfb8158bd6. GitHub Actions run 47154544327: bygg, oberoende API-källkontroll, UX smoke tests och Pages-publicering samtliga godkända. Publicerad datamängd hämtad från exakt denna körnings Pages-artifact och kontrollerad separat.
- 11/11 regelfamiljer godkända, 825 avsnitt (819 API-avsnitt + 6 versionsspecifika kompletteringar), 6 244 källblock, 1 263 listpunkter, 50 tabeller, 16 originalbilder/formler, 9 avdelningsrubriker. Samtliga 11 rådatafiler och 16 bildreferenser verifierade mot SHA-256; inga oregistrerade avsnitt eller saknade bildfiler. Åtta PDF-verifierade bindestreckskorrigeringar bekräftade. Samtliga 6 befintliga TLDR matchar granskat underlag. API-metadata innehåller inga rättelseblad för de 13 ingående original-/ändringsförfattningarna; fem framtida ändringsförfattningar registrerade separat.
- Källverifieringsfas avslutad för denna avgränsade datamängd, med tidigare dokumenterad maskinell PDF-jämförelse (13 PDF, 177 sidor) och källkompletteringar. Detta är inte en garanti om fullständig täckning av all svensk bygglagstiftning eller en manuell juridisk/visuell granskning av varje publicerad paragraf. Nya versioner och källavvikelser omfattas av befintliga publiceringskontroller och kräver vid behov ny granskning. Nästa fas: utforma egna arkitektdiagram; bibehåll källbaseline och originalmaterial.
