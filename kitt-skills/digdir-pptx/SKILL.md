---
name: "digdir-pptx"
description: Digdirs PowerPoint-mal med ikoner og illustrasjoner. Les denne når brukeren ber om en ny presentasjon, PowerPoint, foiler eller slides, og spør alltid brukeren først om Digdir-malen skal brukes. Bruk malen bare etter at brukeren har svart ja. Eksisterende presentasjoner skrives aldri om til malen uten at brukeren ber om det.
---

# Digdir-presentasjoner

Denne skillen bygger, når brukeren har sagt ja til det, nye presentasjoner direkte fra Digdirs mal og visuelle profil. Resultatet får malens masterer, oppsett, logo og kontaktinfo, Digdirs egne ikoner, illustrasjoner og designelementer, og kan redigeres videre i PowerPoint med malens oppsett. Målet er presentasjoner som er gjenkjennelige som Digdir, varierte og pedagogiske.

## Spør alltid først

Skillen er aldri standard. Når brukeren ber om en ny presentasjon, PowerPoint, .pptx, foiler, lysbilder, slides eller deck, også når den skal lages fra et dokument, notat, rapport eller en tidligere samtale, stiller du ett kort spørsmål før du gjør noe annet: «Vil du at jeg bruker Digdir-malen til denne presentasjonen?» Bruk et flervalgsverktøy (ja / nei) hvis det finnes, ellers vanlig tekst. Ikke bygg noe, og ikke lag dreiebok, før brukeren har svart.

- **Ja:** følg resten av denne skillen. Bygg da med Digdir-malen i stedet for et eget fargetema, pptxgenjs eller en annen lysbildetype.
- **Nei, eller uklart svar:** ikke bruk malen. Lag presentasjonen slik du ellers ville gjort (den generelle pptx-skillen eller formatet brukeren ber om), og ikke spør igjen om samme presentasjon.

Spørsmålet stilles hver gang det skal lages en ny presentasjon, også når brukeren har svart ja eller nei tidligere, og også når temaet tydelig handler om Digdir. Unntak: Har brukeren allerede svart i selve bestillingen («lag en presentasjon i Digdir-malen», «uten Digdir-malen», «bruk en annen mal», eller laster opp en annen mal), følger du det uten å spørre. Svaret gjelder den ene presentasjonen og senere endringer i den.

## Eksisterende presentasjoner røres ikke

Presentasjoner brukeren allerede har laget skal aldri skrives om, konverteres eller bygges på nytt i Digdir-malen. Det gjelder filer brukeren laster opp, filer i mapper og prosjekter, presentasjoner fra tidligere samtaler og presentasjoner som er omtalt i minnet. Skal brukeren lese, oppsummere, rette eller utvide en slik presentasjon, gjør du endringen i presentasjonens eget design og nevner ikke malen. Bare når brukeren uttrykkelig ber om det («flytt denne over til Digdir-malen»), bygger du den på nytt med malen, og da som en ny fil slik at originalen blir stående urørt.

## Filer i skillen

- `assets/Digdir-ppt-mal-2025.pptx`: malen (8 masterer, 95 oppsett).
- `assets/ikoner/`, `assets/illustrasjoner/`, `assets/designelementer/`: grafikk fra Digdirs profilveileder.
- `scripts/digdir_deck.py`: bibliotek som åpner malen, legger til foiler etter oppsettnavn og tegner visuelle modeller (prosess, tidslinje, kort, lagmodell, matrise, nav og eiker, nøkkeltall, statusmerker, varselboks, diagram, tabell).
- `references/oppsett.md` + `oppsett-1.jpg` til `oppsett-5.jpg`: alle 95 oppsett med plassholdernummer.
- `references/grafikk.md` + oversiktsark (`ikoner-*.jpg`, `illustrasjoner-*.jpg`, `designelementer.jpg`): navn, motiv og bruk for all grafikk. **Les grafikk.md og se på oversiktsarkene før du velger ikoner eller illustrasjoner.**

## Hvorfor ikke pptxgenjs

pptxgenjs kan ikke gjenbruke masterne i en eksisterende fil. Bygg derfor alltid med `digdir_deck.py` (python-pptx). Den generelle pptx-skillen (`/mnt/skills/public/pptx/SKILL.md`) brukes bare for QA-verktøyene nedenfor.

## Arbeidsflyt

1. **Finn budskapet og målgruppen.** Hva skal tilhøreren forstå, mene eller gjøre etterpå? Er det en muntlig presentasjon (lite tekst, mye visuelt) eller et dokument som leses alene (mer tekst per foil)?
2. **Lag en dreiebok før du koder.** Skriv én linje per foil: budskapstittel, innholdstype og visuell form (se «Pedagogikk og variasjon»). Sjekk variasjonskravene mot dreieboken.
3. **Velg oppsett og grafikk** fra tabellene under, `references/oppsett.md` og `references/grafikk.md`.
4. **Bygg** med `digdir_deck.py` som Python-bibliotek.
5. **QA**: valider, render til bilder og se på hver foil.
6. **Lever** filen i `/mnt/user-data/outputs/` med `present_files`. Nevn kort hvilke grep du har brukt hvis det hjelper brukeren å redigere videre.

## Pedagogikk og variasjon

Velg form etter hva innholdet *er*, ikke etter vane. Samme budskap blir lettere å forstå når formen speiler strukturen i innholdet.

| Innholdet er … | Visuell form | Funksjon eller oppsett |
|---|---|---|
| en rekkefølge, steg, prosess | prosess med nummererte steg og piler | `add_process` |
| utvikling over tid, veikart, historikk | tidslinje | `add_timeline` |
| deler av en helhet, arkitektur, nivåer | lagmodell | `add_layers` |
| sammenligning av to ting, før/etter | to spalter, eller to kort | `Tittel + To spalter`, `add_cards` |
| to dimensjoner, prioritering, vurdering | 2×2-matrise | `add_matrix` |
| relasjoner rundt en kjerne, økosystem | nav og eiker | `add_hub` |
| 3 til 6 likeverdige punkter, tema, tiltak | kort med ikoner | `add_cards` |
| ett tall som skal huskes | stort nøkkeltall | `add_keynumber` eller `Statistikk med …` |
| tall over tid eller mellom grupper | diagram med fremhevet poeng | `add_chart(..., highlight=)` |
| detaljer som skal slås opp | tabell, gjerne med statusceller | `add_table` |
| ett budskap, prinsipp, påstand | stor tekst alene | `Stikktittel og tekst`, `Fullbredde Sitat` |
| noe som må huskes eller er en risiko | varselboks | `add_callout` |
| menneskelig gevinst, overgang, pause | illustrasjon | `add_illustration`, bildeplassholder med illustrasjonsnummer |

**Variasjonskrav** (sjekk dem i dreieboken):

- Aldri mer enn to foiler etter hverandre med samme visuelle form eller oppsett.
- Minst halvparten av innholdsfoliene har en visuell modell, et diagram, ikoner eller en illustrasjon. Ren punktliste maks hver fjerde foil.
- Sett over 8 foiler har tydelig fortellerstruktur: åpning med hovedbudskap, kapittelskille (`Pause (…)`) mellom delene, oppsummering med 3 hovedpunkter, avslutning.
- 2 til 4 illustrasjoner i et vanlig sett; designelement på maks hver tredje til fjerde foil.

**Pedagogiske grep:**

- **Budskapstitler:** tittelen sier konklusjonen («Andelen på felles plattform har doblet seg»), ikke bare temaet («Statistikk»).
- **Gjenkommende modell:** vis en modell (lagmodell, prosess) tidlig, og bruk den igjen senere med `highlight=` på delen dere snakker om («du er her»). Det gir leseren et kart gjennom presentasjonen.
- **Abstrakt, så konkret:** følg et prinsipp eller en modell med et eksempel fra virkeligheten.
- **Fremhev ett poeng:** i diagrammer med `highlight=`, i modeller med mørkeblå flate; resten dempes.
- **Progressiv oppbygging:** heller to eller tre foiler som bygger på hverandre enn én overfylt foil. Fungerer også i PDF, i motsetning til animasjoner.
- **Spørsmål som åpning:** en kapittelstart kan være spørsmålet delen svarer på.

## Anbefalte oppsett etter formål

| Formål | Oppsett | Merknad |
|---|---|---|
| Forside | `Introslide #1` (standard), #2 til #9 for andre farger, #10 til #14 med illustrasjon | [0] tittel, [10] undertittel/dato/arrangement |
| Agenda, punktliste | `Tittel + innhold` | [1]: 3 til 6 punkter |
| Sammenligning | `Tittel + To spalter` | [1] og [10]; første linje som fet overskrift med `"bullet": false` |
| Tekst og bilde | `Tittel + innhold og Bilde`, `Innhold og bilde (…)` | Eget bilde eller Digdir-illustrasjon (`images={10: nr}`) |
| Tekst med Digdir-illustrasjon | `Innhold med illustrasjon 01/02/03` | Gir visuelt preg uten egne bilder |
| Seksjonsskille | `Pause (Blå og Mørk blå)`, `Pause (Rød og Mørk blå)`, `Pause (Mørk blå)` | [0] seksjonsnavn, [1] kort undertekst |
| Nøkkeltall | `Statistikk med seks felter` (6 tall), `Statistikk med tre felt` (3) | Tall i partall-idx, etikett i neste oddetall-idx |
| Ett sterkt budskap | `Stikktittel og tekst` eller `Fullbredde Sitat` | Kort tekst |
| Sitat | `Fullbredde Sitat` (+ Rød/Gul/Blå) | [0] sitat, [11] kilde |
| Tabell, diagram, prosess, tidslinje, egne figurer | `Tittel (Hvit)` eller en farget `Tittel (...)`, eventuelt `Tittel + innhold` med `in_placeholder: 1` | Tegn selv i innholdsområdet |
| Foredragsholder | `Foredragsholder (Blå)` osv. | [0] navn, [1] rolle, [10] portrett |
| Program for arrangement | `Program (Blå og Mørk blå)` | Klokkeslett i [1], poster i [10], `"bullet": false`, maks ca. 11 tegn per post (ellers egen tabell på `Tittel (Blå)`) |
| Skjermbilde av løsning | `Nettside visning (Lys)`, `Laptop med innhold` | Bare med ekte skjermbilde |
| Avslutning | `Avslutning 01` (standard), `Avslutning 02/03/04` med [0] f.eks. «Takk!» | Har kontaktinfo innebygd |

**Farger på foliene:** Hvite innholdsfoiler er standard. Bruk de fargede variantene (Rød, Gul, Blå) og mørkeblå til rytme, gjerne én aksentfarge gjennom hele settet.

**Bildeplassholdere:** Uten bilder fra brukeren kan bildeplassholderne fylles med en Digdir-illustrasjon: `images={10: 41}` gir illustrasjon nr. 41. Velg motiv som passer budskapet, og i høye rammer bare illustrasjoner som tåler beskjæring på sidene (se `references/grafikk.md`). Oppsett for skjermbilder (laptop, mobil, nettside) og foredragsholder krever ekte bilder.

## Digdirs visuelle profil (fra profilveilederen)

**Farger** (`COLORS` i skriptet):

- **Blåsvart** `morkbla` 1E2B3C er tekstfargen i stedet for svart, og mørke flater.
- **Grafikkfargene** `korall` F05F63, `bla` 1E98F5 og `gul` E5AA20 brukes bare til grafikk og flater, **aldri som tekstfarge**.
- **Gul er ikke UU-godkjent.** Den kan være flate eller dekor, men aldri eneste bærer av informasjon.
- **Grå** `gra` 65707D er UU-godkjent mot hvit og brukes til sekundærtekst, kilder og piler.
- **Lyse flater** `lysbla`, `lyskorall`, `lysgul` og `lysgra` (samme som malens fargede bakgrunner) med blåsvart tekst.
- **Emblemfargene** mørk rød C2132C og mørk blå 0062B8 skal bare brukes på emblemene. Ikke bruk dem i egne figurer, diagrammer eller tekst. (Malens røde punkttegn er malens eget valg og får stå.)
- **Statusfarger** (`STATUS`, fra Designsystemet): suksess, advarsel, feil, info, noytral. Bare til status, aldri til pynt.

**Skrift:** Arial er Digdirs Office-font. Ikke bruk andre skrifter (profilfonten NB International er lisensbegrenset; Inter er for web).

**Layout:** Designelementer og dekor skal aldri komme i konflikt med innhold. Rolige flater og god luft. Tydelig avsender (logoen ligger i oppsettene).

**Designelement** (`add_design_element`): sirkel og kvadrat, helst nede til høyre som utsnitt over kanten, i diagonal med logoen øverst til venstre. Bare på foiler med lite innhold og uten malens egne former.

**Ikoner** (`add_icon`): ett ikon per begrep, samme størrelse og farge på samme foil. Strekikonene er blåsvarte og kan farges om (`color="hvit"` på mørk flate). Fellesløsningene har egne ikoner; bruk dem når fellesløsningene nevnes. Informasjonssikkerhetssettet er illustrative fargeikoner for større størrelser.

**Illustrasjoner** (`add_illustration`): konseptet «Mer tid til …». Scener med egen bakgrunnsfarge. Plasser dem i en halvdel av foilen eller i en bildeplassholder, aldri bak tekst.

## Bygge presentasjonen

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from digdir_deck import *

prs = new_deck()
add_slide(prs, "Introslide #3", title="Deling ved kilden", placeholders={10: "Arkitekturforum, mars 2026"})
add_slide(prs, "Stikktittel og tekst", title="Data skal deles der de oppstår, ikke kopieres", placeholders={10: "HOVEDBUDSKAP"})

s = add_slide(prs, "Tittel (Hvit)", title="Arkitekturen har fire lag")
add_layers(s, [{"title": "Brukerflater", "text": "Selvbetjening og apper", "icon": "data-og-telefon"},
               {"title": "Tjenester", "text": "Sammenhengende tjenester", "icon": "samhandling"},
               {"title": "Felleskomponenter", "text": "ID-porten, Maskinporten, KRR", "icon": "nettverk"},
               {"title": "Data", "text": "Beskrevet i Felles datakatalog", "icon": "delt-data"}])

add_slide(prs, "Pause (Blå og Mørk blå)", title="Del 2: Veien videre", body="Hva gjør vi først?")

s = add_slide(prs, "Tittel (Hvit)", title="Vi er nå i steg 2: beskrive")
add_process(s, [{"title": "Kartlegge", "text": "Hvilke data finnes", "icon": "undersokelse"},
                {"title": "Beskrive", "text": "Metadata og begreper", "icon": "begrep"},
                {"title": "Dele", "text": "API og hendelser", "icon": "deling"}], highlight=1)

s = add_slide(prs, "Tittel + innhold og Bilde", title="Brukeren merker forskjellen",
              body=["Færre skjema", "Svar raskere"], images={10: 41})   # illustrasjon nr. 41

s = add_slide(prs, "Tittel (Hvit)", title="Andelen på felles plattform har doblet seg")
add_chart(s, "column", ["2022", "2024", "2026"], {"Andel (%)": [24, 37, 52]}, box=(1.2, 2.5, 15.4, 4.7), highlight=2)
add_callout(s, "Tallene for 2026 er foreløpige.", box=(1.2, 7.4, 15.4, 1.1))

s = add_slide(prs, "Tittel (Hvit)", title="Oppsummering")
add_cards(s, [("Felles prinsipper", "gir forutsigbar samhandling"), ("Fire lag", "skiller ansvar")],
          box=(1.2, 2.6, 11.5, 5.0), cols=1)
add_design_element(s, "korall-morkbla", height=4.2)

add_slide(prs, "Avslutning 01")
save(prs, "/mnt/user-data/outputs/deling-ved-kilden.pptx", title="Deling ved kilden")
```

**Foiler og tekst:** `new_deck()`, `add_slide(prs, oppsett, title=, body=, placeholders={idx: tekst}, images={idx: fil eller illustrasjonsnr.}, notes=, keep_empty=False)`, `fill_text`, `placeholder`, `placeholder_box`, `remove_empty_placeholders`, `save`. Tekst er en streng (`\n` gir nytt avsnitt, `**fet**`) eller en liste med strenger eller `{"text", "level", "bold", "bullet": False, "size", "color", "align"}`.

**Visuelle modeller** (alle tar `slide` først; `box=(x, y, b, h)` i tommer, standard innholdsområde `CONTENT = (1.2, 2.6, 15.4, 6.0)`; elementer er «tittel», `(tittel, tekst)` eller `{"title", "text", "icon"}`):

| Funksjon | Viktige argumenter |
|---|---|
| `add_process(slide, steps, highlight=, numbered=True)` | 3 til 5 steg; `highlight` = «du er her» |
| `add_timeline(slide, events, highlight=)` | 3 til 6 hendelser `(når, tekst)` |
| `add_cards(slide, items, cols=, highlight=)` | 2 til 8 kort; høyden krymper til innholdet |
| `add_layers(slide, layers, highlight=)` | 3 til 6 lag, øverste først |
| `add_matrix(slide, quadrants, x_label=, y_label=, highlight=)` | rekkefølge: øverst venstre, øverst høyre, nederst venstre, nederst høyre |
| `add_hub(slide, center, spokes)` | 3 til 8 eiker, gjerne med ikoner |
| `add_keynumber(slide, number, label, box=, source=)` | ett tall, gjerne sammen med en illustrasjon |
| `add_chart(slide, kind, categories, series, box=, highlight=)` | bar, column, stacked_column, stacked_bar, line, pie, doughnut |
| `add_table(slide, rows, box=, col_widths=)` | celle `{"text": "I rute", "status": "suksess"}` gir statuscelle |
| `add_callout(slide, text, box=, status="info")` | «Merk», «Viktig»; status info, advarsel, feil, suksess |
| `add_tag(slide, text, x, y, status=)` | liten statusmerkelapp |
| `add_icon(slide, navn, x, y, size, color=)` | navn fra `references/grafikk.md` |
| `add_illustration(slide, nr, box=, focus=)` | nr. 1 til 52, beskjæres til rammen |
| `add_design_element(slide, navn, corner=, height=)` | korall-morkbla, bla-morkbla, gul-morkbla, korall, gul, bla |
| `add_box(slide, box, innhold, fill=, shape=)` | fritt kort eller tekstfelt; `add_arrow`, `add_badge` for egne figurer |

Skal du plassere tabell eller diagram i en innholdsplassholder: `add_slide(..., keep_empty=True)`, så `add_table/add_chart(..., in_placeholder=1)`, så `remove_empty_placeholders(slide)`. JSON-spesifikasjon finnes også (`python digdir_deck.py spec.json ut.pptx`, se docstring i `build_from_spec`), men Python-biblioteket er enklest når du bruker visuelle modeller.

## Tekstmengde og størrelser

Lysbildet er 17,78 × 10 tommer, så alt er større enn på et vanlig lysbilde. Malens brødtekst er 36 pt og titler 48 pt. Hjelpefunksjonene bruker 26 til 34 pt. Ikke gå under 20 pt (kilder og aksetekster), og ikke under 24 pt for vanlig tekst.

Plassholderne krymper ikke tekst automatisk, så tekst som ikke får plass, renner over:

- `Tittel + innhold` [1]: maks ca. 6 linjer à 55 tegn. Ved mer innhold: del foilen, eller sett `"size": 28`.
- `Tittel + To spalter`: maks ca. 5 linjer à 28 tegn per spalte.
- Titler: én linje på brede oppsett (ca. 50 tegn), maks to linjer på halvbredde oppsett.
- Kort, prosessteg og lag: tittel 1 til 3 ord, tekst maks ca. 8 til 10 ord.
- Statistikk: tall maks 4 til 5 tegn, etikett maks 3 til 4 ord. Sitat under 20 ord.

## Kvalitetskontroll

```bash
PPTX=/mnt/skills/public/pptx/scripts
python $PPTX/office/validate.py deck.pptx --original <skill>/assets/Digdir-ppt-mal-2025.pptx
python $PPTX/office/soffice.py --headless --convert-to pdf deck.pptx
rm -f slide-*.jpg && pdftoppm -jpeg -r 50 deck.pdf slide && ls -1 "$PWD"/slide-*.jpg
python $PPTX/slide_text.py deck.pptx
```

Se på hver foil og sjekk:

- tekst som renner over, titler på tre linjer, ord som brytes midt i
- overlapp mellom egne figurer og logo, illustrasjoner eller designelement
- lav kontrast, og grafikkfarger brukt som tekstfarge
- emblemfargene brukt utenfor emblemet
- variasjonskravene i dreieboken

Rett i koden og bygg på nytt.

## Fallgruver

- Oppsettnavn må stemme eksakt (`Tittel + innhold`, men `Tittel og innhold (Blå)`). Feil navn gir en feilmelding med lignende navn.
- Behold malens masterer og oppsett; brukeren skal kunne bytte oppsett i PowerPoint etterpå.
- På forsider og pausefoiler gir `level: 1` punkttegn i hvitt eller usynlig tekst. Bruk bare nivå 0 der.
- `Tittel (Hvit)` og `Tom (…)` har ikke logo; bruk dem til egne figurer, men la ikke hele settet bestå av dem.
- `Program`-oppsettene har ordet «Program» innebygd og ingen tittelplassholder.
- `Avslutning 01` har ingen plassholdere og trenger ikke innhold.
- Talernotater legges i `notes`, aldri som tekst på foilen.
