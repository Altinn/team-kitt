# Lovdata MCP demo guide

**MCP endpoint:** `https://lovdata-mcp.happypond-fe66d7a5.norwayeast.azurecontainerapps.io/mcp`

Hosted in Azure (Norway East). Open, no login. The data is rebuilt from Lovdata
publicData every time the image is built; check `about` for the current date.

## What it is (30-second pitch)

> "Lovdata MCP connects AI assistants like Claude, ChatGPT and Copilot to Norwegian
> law, using Lovdata's open data. Instead of the model answering from memory and making
> up section numbers, it looks up the actual text. It finds the right law, fetches the
> exact section, gives you a Lovdata link, and checks that the citation exists. It also
> knows the official gazette (Norsk Lovtidend), so it can tell you which act changed a
> law and when. It covers 753 laws, 5,192 central regulations, about 94,600 sections
> and 39,500 Lovtidend publications. It's read-only and open data (NLOD 2.0)."

MCP (Model Context Protocol) is a standard way to plug tools into AI assistants. You
connect it once, and the assistant decides by itself when to use the tools.

## Connect a client

Use one of these, not several, or the tools show up twice.

- **Claude (desktop or web):** Settings → Connectors → Add custom connector. Name it
  "Lovdata" and paste the endpoint URL.
- **Claude Desktop via config file** (`claude_desktop_config.json`, needs Node):

  ```json
  {
    "mcpServers": {
      "lovdata": {
        "command": "npx",
        "args": ["-y", "mcp-remote", "https://lovdata-mcp.happypond-fe66d7a5.norwayeast.azurecontainerapps.io/mcp"]
      }
    }
  }
  ```

  Quit Claude Desktop completely (Cmd+Q) and reopen it after editing.
- **ChatGPT:** Settings → Connectors (developer mode) → add the endpoint URL.
- **VS Code Copilot:** `.vscode/mcp.json`:

  ```json
  {
    "servers": {
      "lovdata": {
        "type": "http",
        "url": "https://lovdata-mcp.happypond-fe66d7a5.norwayeast.azurecontainerapps.io/mcp"
      }
    }
  }
  ```

## Before the demo

1. Check that the server is up:

   ```bash
   curl https://lovdata-mcp.happypond-fe66d7a5.norwayeast.azurecontainerapps.io/health
   ```

   It should return `"status":"ok"`. The server is always running, so there is no slow
   first call.
2. Connect your client and run your demo questions once, so nothing surprises you.

## Demo script (about 10 minutes, in this order)

1. **"Hva inneholder denne serveren, og hvor ferske er dataene?"**
   - It calls `about`. Point out the counts and the archive date, which should be the
     day the image was built.
2. **"Hva er klagefristen etter forvaltningsloven? Siter paragrafen."**
   - It should find fvl. § 29 ("3 uker") with a Lovdata link: find the law, fetch the
     section, cite it.
   - Talking point: there are two laws called forvaltningsloven, the 1967 law and the new
     2025 law, which is not in force yet ("Kongen bestemmer"). If the model asks which
     one you mean, that shows it works from real data. If it quotes the 2025 law, ask
     "Er denne i kraft?"
3. **The Digdir angle: "Hvilke regler gir Digitaliseringsdirektoratet myndighet til
   tilsyn med universell utforming av IKT?"**
   - It finds the UU regulation (FOR-2013-06-21-732): § 5 supervision, § 6 orders,
     § 7 daily fines, § 8 complaints, plus likestillings- og diskrimineringsloven § 36a.
4. **New: "Når ble eForvaltningsforskriften sist endret, og av hva?"**
   - It uses Lovtidend and finds the amending regulation of **4 December 2026**
     (FOR-2026-12-04-2641), plus earlier ones from 2022 and 2014.
   - This shows the data is current to within days, not months.
5. **New: "Hvilke lover har endret offentleglova i 2026?"**
   - It finds the new **dataforvaltningsloven** (LOV-2026-06-19-36) and the 2026 act on
     reviews of public bodies' handling of violence cases.
   - Follow up with "Hva er formålet med dataforvaltningsloven?" (§ 1). Note that it is
     also not in force yet ("Kongen bestemmer").
6. **"Hva sier offentleglova § 3?"** or **"arbeidsmiljøloven § 10-4 om arbeidstid"**
   - A quick, exact lookup of one section.
7. **Catching made-up citations: "Sjekk om offentleglova § 250 finnes."**
   - The server answers that the law exists but the section does not. This is the key
     point: the model can check itself instead of making things up.

## Avoid on stage

- **Broad single-word searches.** Search matches keywords; it doesn't understand meaning.
  "klagefrist" alone returns fagskole regulations. Always name the law and the concept
  together, or say "bare lover".
- **Trusting "in force" for brand-new laws.** The new forvaltningsloven and
  dataforvaltningsloven are marked `in_force` but have `date_in_force: "Kongen
  bestemmer"`. Say "vedtatt, men ikke satt i kraft".
- **Questions about older versions of a law, case law or preparatory works.** That
  data isn't included, and the server will say so.
- **Local regulations** (municipal and county, Lovtidend avd. II). Not included yet.
- **Reading long sections aloud.** Some lettered lists are run together in the
  extracted text.
- **Validating citations in plain form** like "fvl § 29". That tool only accepts
  Lovdata IDs. The model usually looks up the ID first.

## Closing message and handing out access

> "It's a prototype that finds and cites, it doesn't give legal advice. Always check
> important answers on lovdata.no. Try it: [endpoint URL]. Please don't put personal or
> sensitive case details in your questions."

Then share the endpoint URL and the client setup steps above.
