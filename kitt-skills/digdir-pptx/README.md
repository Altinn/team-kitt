# Digdir-presentasjoner (PowerPoint-mal)

En skill som lar Claude og andre KI-agenter lage nye PowerPoint-presentasjoner i Digdirs mal
(`Digdir-ppt-mal-2025.pptx`), med Digdirs egne ikoner, illustrasjoner og designelementer fra
profilveilederen.

Når du ber om en ny presentasjon, spør agenten alltid først om Digdir-malen skal brukes. Svarer du
ja, bygger den foilene fra malens oppsett, velger visuelle modeller etter innholdet (prosess,
tidslinje, lagmodell, kort med ikoner, nøkkeltall, diagram, tabell) og sjekker resultatet før den
leverer `.pptx`-filen. Eksisterende presentasjoner skrives aldri om til malen uten at du ber om det.

## Installere

Velg den måten som passer deg. Alle henter skillen rett fra
[Altinn/team-kitt](https://github.com/Altinn/team-kitt/tree/main/kitt-skills/digdir-pptx).

### I Claude-appen (claude.ai og Claude Desktop)

1. Gå til **Customize → Plugins** ([claude.ai/customize/plugins](https://claude.ai/customize/plugins)).
2. Velg **Add → Add marketplace**, skriv `Altinn/team-kitt` og legg den til.
3. Finn **digdir-pptx** i listen og velg **Add**.
4. Sjekk at **Code execution and file creation** er slått på under **Settings → Capabilities**.
   Skillen trenger det for å lage `.pptx`-filen.

**For administratorer i Claude:** en eier av organisasjonen kan legge skillen ut for alle under
**Organization settings → Plugins & skills**, og velge om den skal være tilgjengelig eller
installert som standard.

### I Claude Code

Skriv dette i en Claude Code-økt:

```text
/plugin marketplace add Altinn/team-kitt
/plugin install digdir-pptx@kitt-skills
```

Eller i terminalen:

```bash
claude plugin marketplace add Altinn/team-kitt
claude plugin install digdir-pptx@kitt-skills
```

Oppdater senere med `claude plugin marketplace update kitt-skills`.

### Andre agenter (Codex, Cursor, Copilot med flere)

```bash
npx skills add Altinn/team-kitt --skill digdir-pptx
```

Kommandoen spør hvilke agenter skillen skal installeres for. Legg til `-g` for å installere den for
alle prosjektene dine. Krever Node.js 22.

### Med APM (Agent Package Manager)

Bare hvis du allerede bruker APM:

```bash
apm install Altinn/team-kitt/kitt-skills/digdir-pptx
```

## Bruke

Be om en presentasjon som vanlig, for eksempel «Lag en presentasjon om deling av data for
arkitekturforum». Agenten spør om Digdir-malen skal brukes, og svarer du ja, tas skillen i bruk.
Du kan også si det direkte: «Lag en presentasjon i Digdir-malen om …».

## Krav

- Python 3 med `python-pptx` og `Pillow` (`pip install python-pptx Pillow`). I Claude-appen er
  dette allerede på plass.
- For den visuelle kvalitetskontrollen: LibreOffice (`soffice`) og Poppler (`pdftoppm`). Uten dem
  lages presentasjonen likevel, men agenten kan ikke se på foliene før den leverer.

## Innhold

| Mappe | Innhold |
|---|---|
| `SKILL.md` | Instruksjonene agenten følger |
| `scripts/digdir_deck.py` | Python-bibliotek som åpner malen og tegner visuelle modeller |
| `assets/` | Malen, ikoner, illustrasjoner og designelementer |
| `references/` | Oversikt over alle 95 oppsett og all grafikk |

## Eier

Dirk Stuart Lammering, [dirk.stuart.lammering@digdir.no](mailto:dirk.stuart.lammering@digdir.no).
Spørsmål og forslag kan også meldes som issue i
[Altinn/team-kitt](https://github.com/Altinn/team-kitt/issues).
