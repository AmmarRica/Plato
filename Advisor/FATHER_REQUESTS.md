# Father requests for Plato

> **Archive (2026-12-12).** Requests now live in **Aiden** as stories assigned to this child (DESIGN_GUIDE `D-007`; see CLAUDE.md). Everything still under Open below was moved there on 2026-12-12: work it from Aiden, not from here. Never add to this file.

One-off requests from Ammar ("father") to **Plato** only. Lasting rules are in [DESIGN_GUIDE.md](DESIGN_GUIDE.md).

## How it works
- Check this file on **every prompt** in this child, before anything else.
- Do each request under **Open**. When it is done, move it to **Done** and add `- Done YYYY-MM-DD: short note`, so it never runs again.
- Does not apply to Plato? Move it to Done with `- Done YYYY-MM-DD: n/a, reason`.
- Blocked or unsure? Leave it in Open, add a `- note:` line, and tell Ammar.
- New requests are added at the top of Open by grandpa (the coordinator). Only this file is Plato's to edit in `father/`; the guide and roster are copies.

## Open

### FR-004 Check separation of duties (added 2026-12-10)
Review this child against DESIGN_GUIDE `D-004`. Find anything that writes into a sibling (its files, database, volume or code) or was built for a sibling. List each one in a `- note:` line and tell Ammar; ask before removing it. Writes through an API the sibling opened for it (e.g. Plato to Aiden stories) are fine. Nothing found: move to Done with "clean".

### FR-002 Plato "Want to try" places to Aiden (added 2026-12-10)
Send each "Want to try" place to Aiden as a story, with the place details (address, notes, map link) in the story description. Use Aiden's API only, skip places already sent, never delete in Aiden. Rule: DESIGN_GUIDE `D-004`.

### FR-001 Tabs instead of scrolling on desktop (added 2026-12-10)
On desktop, fit each page on one screen as much as possible. Split long pages into tabs (or panels) instead of making Ammar scroll. Rule: DESIGN_GUIDE `D-001`.

## Done
_(none yet)_
