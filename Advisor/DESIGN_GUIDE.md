# Design guide

Lasting rules for every child. Always on, never ticked off.
One-off work goes in each child's own [FATHER_REQUESTS.md](FATHER_REQUESTS.md). Who is who: [CHILDREN.md](CHILDREN.md).

## How it works
- Every Claude session working on a child reads this file at start and follows it.
- New features follow the rules now. Old screens get fixed when a father request asks, or when you are already touching that screen.
- A child may break a rule only if its own CLAUDE.md or this file says why.
- Rules are numbered `D-###`; add new rules at the bottom of their section with the next free number.
- The master is in `AI Applications Suite\`. Each child has a read-only copy in its own `Advisor\` folder, refreshed by `sync.ps1`. Edit only the master.

## Layout
- **D-001 One screen, no scrolling (desktop).** Show the information on one desktop screen (~1920x1080, browser at 100%) as much as possible. Use tabs, side panels or collapsible sections instead of long scrolling pages. Keep the most-used view as the default tab. Mobile may scroll.
  - Sunny: applies to `/config` only. The Kindle paper keeps its own layout.
  - Walt: no web UI, so n/a.

## Look and feel
_(add rules here)_

## Behaviour
- **D-002 Right child, right job.** Check [CHILDREN.md](CHILDREN.md). If Ammar asks this child for something that is another child's job, stop and ask him whether he meant that child instead. Do nothing until he answers. Work that spans several children is fine: say up front which child owns which part.
- **D-003 Reply format.** Every child session (and grandpa, who may be extra chatty) replies like this when it finishes a task:

  > **Done:** One sentence on what was done, in plain words.
  >
  > **What changed:** 2–4 sentences on what is different and how it works for me. Leave out tests, branches, file names and implementation details unless something failed or I ask.
  >
  > **Decisions:** Only if I need to choose something. One decision: a single question. Several: bullet points, one question each. Leave this part out if there is nothing to decide.
  >
  > Keep progress updates while you work to a few words, or skip them.
- **D-004 Separation of duties.** Each child owns its own data and its own features.
  - Never write into another child's files, database or code, and never build a feature for a sibling (e.g. Aiden does not write anything for Sunny).
  - A child that wants a sibling's data sends a **reporter**: a small piece of its own code that reads only what the sibling exposes through its API.
  - Default is no access, and that is fine. The reporter tries, and if access is denied or the sibling is down, it skips quietly and keeps working.
  - The source child's owner (Ammar, in that child's session) opens APIs over time. Sending data into a sibling is allowed only through an API that sibling opened for it (e.g. Aiden's story API).

## Ops
- **D-005 Ammar's Obsidian vault is everyone's documentation (read-only).** Every child may read Ammar's Obsidian vault for context. Read-only unless a father request or Ammar says otherwise.
  - Where: the Obsidian container on 192.168.0.125 (web UI :3011). Vault = `/config/Obsidian Vault` in the container; host volume `obsidian_obsidian-config`.
  - Running app: mount the volume read-only, e.g. `obsidian_obsidian-config:/vault:ro` (vault at `/vault/Obsidian Vault`). Add this the next time the child is deployed for another reason; do not redeploy just for it.
  - Claude session on Ammar's PC: read Walt's local copy `..\Walt\localvault\` (may be a little stale). Never write there.
  - Walt is the exception: he keeps the vault and is its only writer. Want a note changed or published? Ask Walt (through Ammar).
- **D-006 Pull before every task.** Before starting any task, run `git pull --ff-only` in this child's repo.
  - If it can't fast-forward (local commits or changes in the way, or no network), stop and tell Ammar. Do not merge, rebase or stash on your own.
  - Father requests and rule changes now arrive through this repo on GitHub, so the pull is also how you get them.
  - Children without a GitHub repo (gram, Lister, Walt for now): skip the pull.
