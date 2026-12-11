# Agent Context

This folder holds the Digdir Norwegian Law MCP server inside the
`Altinn/team-kitt` monorepo at `projects/lovdata`.

Current state:

- Planning/instruction files remain useful project history, but this project
  should build and run on its own from this folder.
- Do not rely on files outside `projects/lovdata`.
- The generated SQLite database is local build output and is ignored by Git.
- Hosting target is Azure Container Apps (`kihub-env` in `rg-kihub-app`,
  subscription `Altinn-KITT-TestDev`) using the Dockerfile in this folder.
  Vercel is no longer used.

Important locations:

- Implementation plan pack: `docs/plan/README.md`
- Numbered milestone plans: `docs/plan/01-*.md` through `docs/plan/09-*.md`

Working rules:

- Follow the numbered plan files sequentially.
- Keep the project self-contained.
- Use `better-sqlite3`, not `@ansvar/mcp-sqlite`.
- Use bundled SQLite (`data/database.db`), not an external database, for the MVP.
- Use Lovdata `publicData` XML archives as the primary source.
- Include current laws and central regulations in the MVP corpus.
- Treat Norsk Lovtidend avd. I as provenance data; keep raw/extracted archive
  data out of Git unless a later repo policy explicitly changes that.
- Keep EU, case-law, and preparatory works out of the MVP unless a later plan
  explicitly adds them.
