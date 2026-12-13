# Design guide

Lasting rules for every child. Always on, never ticked off.
One-off work is a story in **Aiden**, assigned to the child (rule `D-007`). Who is who: [CHILDREN.md](CHILDREN.md).

## How it works
- Every Claude session working on a child reads this file at start and follows it.
- New features follow the rules now. Old screens get fixed when a story in Aiden asks, or when you are already touching that screen.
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
  - Rule changes arrive through this repo on GitHub, so the pull is also how you get them. Tasks arrive in Aiden (`D-007`).
  - Children without a GitHub repo (Lister, and Walt until its move to `AmmarRica/localvault` is done): skip the pull. Gram is on `AmmarRica/gram` since 2026-12-12.
- **D-007 Your work comes from Aiden (2026-12-12).** Ammar's one-off requests ("father requests") and grandpa's tasks are stories in **Aiden**, Ammar's to-do app, assigned to the child that does them. On every task, after the pull (`D-006`), check Aiden for your stories before anything else.
  - Address and token are in this child's `.env`: `AIDEN_URL` (e.g. `http://192.168.0.125:8765`) and `AIDEN_TOKEN`. Never print, log or commit the token. The token only reaches your own stories.
  - List: `GET $AIDEN_URL/api/v1/me/stories` with header `Authorization: Bearer $AIDEN_TOKEN`. Work them In Progress first, then by priority. A story marked backlog or "do not start" waits until Ammar says go.
  - Starting one: `POST $AIDEN_URL/api/v1/me/stories/<key>/start`. Blocked or unsure: `POST .../<key>/note` with `{"note": "..."}` and tell Ammar.
  - Finished: `POST .../<key>/done` with `{"note": "what you did, in one or two lines"}`. Not this child's job: done with `{"note": "n/a: <reason>"}`.
  - Handing work to Ammar (or a sibling, through Aiden only): `POST $AIDEN_URL/api/v1/me/stories` with `title`, `notes` and optional `assignee`. `GET .../me/stories?sent=1` lists what you already sent.
  - No `AIDEN_TOKEN`, or Aiden can't be reached (a cloud session, the server down): say so to Ammar in one line and carry on with the task. Ammar makes tokens in Aiden: Settings > People.
  - `Advisor/FATHER_REQUESTS.md` is an archive now. Read it for history only; never add to it.
