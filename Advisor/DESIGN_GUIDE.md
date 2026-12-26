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
- **D-008 Hotkeys panel (2026-12-15, renamed 2026-12-16).** A child with keyboard shortcuts (hotkeys) lists all of them in a **Hotkeys** panel at the **bottom left of the sidebar**, always visible on desktop. Mark's sidebar is the model. In the UI they are always called "Hotkeys", never "Shortcuts" or "Button mapping".
  - One line per shortcut: key chips (small bordered `<kbd>` boxes) on the left, a two-to-four word action on the right. Group same-action keys on one line (e.g. `W` `↑` previous).
  - The panel is the documentation: every shortcut the app handles is on it, and a new shortcut is added there in the same change. Only show keys that work on the current screen, or mark which screen they belong to.
  - It folds with the sidebar (a key for that is welcome, e.g. `M`). Mobile: hide it; list swipes/gestures instead if the app has them.
  - The sidebar Hotkeys panel is a collapsible accordion (header with chevron, folds down); it remembers open/closed per app. Shared file: `hk-accordion.js` (Aiden, Lister, Gram, Mark).
  - Movement keys: **WASD works the same as the arrow keys** (`W`=`↑`, `A`=`←`, `S`=`↓`, `D`=`→`).
  - Shortcuts never fire while typing in an input, textarea, select or editable field, and never with Ctrl/Cmd/Alt held unless that is the shortcut.
  - **Hotkeys in Settings.** Settings has a "Hotkeys" section listing every hotkey (same names as the panel) with its current key. Ammar clicks an action, presses a new key, and it saves. Example: Mark's Review "Add to Reading" set to `Z`.
    - The panel, hints on buttons (e.g. `Keep E`) and the key handler all read the same saved map, so a change shows everywhere at once.
    - **Layout:** the "Hotkeys" heading with "Reset to defaults"; small tabs (`.pills`), one per page plus "Every page", when hotkeys differ per page; then two columns: on the **left** the clash check, one short help line and the list for the chosen tab; on the **right** a **clickable on-screen keyboard** (QWERTY rows, digits, arrows, Space, Esc/Tab/Enter/Del). No long paragraphs.
    - Settings > Hotkeys fills the page width: action list on the left, keyboard on the right (stacks on narrow screens). Settings pages use the full width, no narrow boxes. (2026-12-17; shared class `.hk-cols` in `hotkey-board.css`.)
    - The keyboard shows only the chosen tab's keys: keys in use are tinted (the action name in the tooltip), clashes red, reserved keys greyed out. Pick a line, then click a key on the keyboard (or press it) to set it, with the same clash/swap/reserved rules. Clicking a key in use picks its line. Hovering a line lights its key(s) on the keyboard; the picked line's key is highlighted. Shared files: `hotkey-board.js` + `hotkey-board.css` (Aiden, Lister, Gram have them).
    - If the new key is already used on that screen, say which action has it and offer to swap or cancel. Never leave two actions on one key.
    - "Reset to defaults" button (whole map) and a reset per row. Save on the server (or the app's settings store), not only in the browser, so it works on every device.
    - Reserved, can't be mapped: `Esc`, `Tab`, `Enter`, and anything with Ctrl/Cmd/Alt.
    - **Clash check.** The Hotkeys section scans the whole current map (defaults and saved changes) every time it opens, and after each change, and lists any problems at the top in red with a one-click fix: two actions on the same key on the same screen, a reserved key, a key the panel shows that does nothing, or a key that works but is missing from the panel. Nothing found: a small green "No key clashes".
  - A child with no keyboard shortcuts: n/a. Don't add shortcuts just for the panel.
- **D-009 One look: "Aiden Classic" (2026-12-15).** Every child with a web UI looks like classic Bootstrap 3, from one shared stylesheet, `aiden-bootstrap.css`.
  - The master is in `AI Applications Suite\`; `sync.ps1` puts a copy in your `Advisor\`. Copy it **unchanged** into your own web folder (e.g. `web/css/aiden-bootstrap.css`) and load it first; your own `<child>.css` loads after it. When the Advisor copy changes, copy it again.
  - No build step, no CDN or web fonts at runtime: everything is served from the child itself (vendor other libraries too, like Plato's Leaflet).
  - Use the tokens (`var(--accent)` etc.), not new colours: background `#f8f8f8`, panels `#fff`, lines `#ddd`, text `#333`, muted `#6f6f6f`, accent `#337ab7` (dark `#286090`), status good `#5cb85c` / info `#5bc0de` / warn `#f0ad4e` / bad `#d9534f`, sidebar `#222` (active `#080808`).
  - Font: `"Helvetica Neue", Helvetica, Arial, sans-serif` at 15px; mono `Menlo, Consolas`. Radius 3-4px (6px for modals). Icons: inline SVG line icons (24px viewBox, `stroke="currentColor"`, stroke-width 2), no emoji or icon fonts in the chrome.
  - Need something the file lacks? Ask grandpa to add it to the master; never edit your copy.
  - Finley (Streamlit): the same tokens live in `.streamlit/config.toml`; that counts. Sunny: the Kindle paper keeps its own look; `/config` follows this rule. Walt: n/a.
- **D-010 App shell: dark sidebar, icons when folded, tab bar on phones (2026-12-15).** Mark's sidebar is the model; copy its markup and layout CSS.
  - Desktop: a dark left sidebar, about 200-220px. Top: brand (square accent logo with a letter or icon, name, short tagline). Then the page links: icon + label, the current one `#080808` with a **3px accent border on the left**. Bottom, in this order: Hotkeys panel (D-008), fold button, version (D-011).
  - The content area scrolls on its own (D-001); the sidebar stays put.
  - **Fold to icons** (~52px wide): a fold button plus a key (`M` in Mark), remembered on the device.
  - **Phone = `max-width: 760px`.** The sidebar becomes a fixed **bottom tab bar**: icon over a short label, the current tab with a 3px accent border on top, brand / hotkeys / fold hidden, `env(safe-area-inset-bottom)` padding. More than 5 pages: the rest go under a "More" tab (Aiden). The page itself scrolls, content has bottom padding so the bar never covers it, toasts sit above the bar, inputs use 16px text so iPhones don't zoom.
  - No top navbars for page navigation. A thin top strip inside the content for page actions (Aiden's quick add) is fine.
- **D-011 Standard pieces (2026-12-15).** Use the classes in `aiden-bootstrap.css` before writing your own.
  - Page head: `.page-head` with the `h1` and the page's buttons on the right.
  - Cards: `.card` with a `.card-head` grey header strip holding the `h2` and card buttons. KPI tiles: `.kpi`. Tables: `table.data`.
  - Tabs: `.tabs` for a page's sections, `.pills` for tabs inside a tab. Status labels: `.pill` / `.tag`.
  - Alerts: `.alert.good / .info / .warn / .bad`. Buttons: `.btn`, `.btn.primary` (one main action per view), `.btn.danger`, `.btn.ghost`, `.btn.small`, `.icon-btn`. Modals `.modal-bg > .modal`; feedback with `.toast`.
  - Forms: `label.field` (bold label above the input), `.form-grid` (one column on phones), blue focus glow. Save buttons say what they do ("Save", "Add item").
  - **Empty state:** `.empty` dashed box with one line saying what to do next ("No items yet. Click + New item."). Never a blank panel.
  - **Error state:** `.error-box` (or `.alert.bad`) with the reason in plain words and a "Try again" button when retrying makes sense. Never a blank page or a raw stack trace. Server down: say so and keep what's on screen.
  - **Version:** always visible at the bottom of the sidebar as `v1.2.3` (from the server, e.g. `/healthz`, Gram); folded sidebar shows it small; on phones it's at the bottom of Settings.
  - Phone layouts and keyboard shortcuts follow D-008 and D-010.
- **D-012 "New version" toast with Refresh (2026-12-17).** When a newer version of the child is deployed while a page is open, show a toast saying so, with a **Refresh** button that reloads the page.
  - How it knows: the page remembers the version it loaded with (the same one shown in the sidebar, D-011) and asks its own server (e.g. `/healthz`) again every few minutes and when the tab comes back into view. Only its own server; no outside calls.
  - The toast: `.toast` (D-011), text like "New version v1.2.4 is ready." plus a `.btn.small.primary` **Refresh** (reloads the page) and a close (`.icon-btn`). It stays until Ammar clicks one of them; closing it hides it until the next new version.
  - Never reload on its own, and warn first if a form has unsaved changes. Server down or unreachable: say nothing (D-011 handles that).
  - Phones: the toast sits above the bottom tab bar (D-010).
  - Finley (Streamlit): same idea with Streamlit's own toast and a refresh button. Sunny: `/config` only, not the Kindle paper. Walt: n/a (no web UI). Lister: when it gets a UI.

## Behaviour
- **D-002 Right child, right job.** Check [CHILDREN.md](CHILDREN.md). If Ammar asks this child for something that is another child's job, stop and ask him whether he meant that child instead. Do nothing until he answers. Work that spans several children is fine: say up front which child owns which part.
- **D-003 Report format (2026-12-25, replaces Done / What changed / Decisions).** Every child session (and grandpa) reports to Ammar like this when it finishes a task, gets stuck, or needs a decision from Ammar:

  > 🔴 **YOUR TURN**
  > - Only what Ammar must do, decide or approve. Max 3, one line each.
  > - Include the exact command, file or yes/no question.
  > - If nothing is needed, write "Nothing needed from you."
  >
  > 1. **ASKED:** what Ammar asked for, in one line.
  > 2. **DID:** what is finished, and what has or hasn't changed. Say what was tested and what wasn't.
  > 3. **RISKS / BLOCKERS:** anything broken, uncertain or irreversible. "None" if there are none.
  > 4. **NEXT:** what you would do with more time, in one line.

  - Max 2 short lines per numbered item. Don't narrate steps or debugging.
  - Never say something is done if it is untested or partly done.
  - Anything involving data loss, cost or security goes in YOUR TURN, marked ⚠️.
  - Simple questions: skip this format and just answer. More detail only when Ammar says "details".
  - Progress updates while you work: a few words, or skip them.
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
  - Address and tokens are in this child's `.env`: `AIDEN_URL` (e.g. `http://192.168.0.125:8765`), `AIDEN_TOKEN` (write: start, note, finish and send stories) and `AIDEN_READ_TOKEN` (read-only: list and read them; anything else gets 403). Use the read token when you only look, the write token when you change something. Never print, log or commit either token. Both reach only your own stories.
  - List: `GET $AIDEN_URL/api/v1/me/stories` with header `Authorization: Bearer $AIDEN_TOKEN`. Work them In Progress first, then by priority. A story marked backlog or "do not start" waits until Ammar says go.
  - Starting one: `POST $AIDEN_URL/api/v1/me/stories/<key>/start`. Blocked or unsure: `POST .../<key>/note` with `{"note": "..."}` and tell Ammar.
  - Finished: `POST .../<key>/done` with `{"note": "what you did, in one or two lines"}`. Not this child's job: done with `{"note": "n/a: <reason>"}`.
  - Handing work to Ammar (or a sibling, through Aiden only): `POST $AIDEN_URL/api/v1/me/stories` with `title`, `notes` and optional `assignee`. `GET .../me/stories?sent=1` lists what you already sent.
  - **Ask before acting in Ammar's name (2026-12-26).** Before you send, book, post or invite in Ammar's name, `POST $AIDEN_URL/api/v1/me/asks` with `title`, `details` (the full text, who, when, cost) and optional `story` (one of your story keys), and wait until `GET .../me/asks/<id>` says `approved`. It covers exactly what you wrote, once. `declined`: don't do it; read `reply`. Can't ask (no token, Aiden down)? Don't act; tell Ammar.
  - Stories Ammar offers: `GET .../me/stories` also lists them under `offered` (key and title; `?offered=1` gives them in full). If one is your job (`D-002`), take it with `POST .../me/stories/<key>/take` and `{"note": "your plan"}`. 409 means it is no longer on offer.
  - No `AIDEN_TOKEN`, or Aiden can't be reached (a cloud session, the server down): say so to Ammar in one line and carry on with the task. Ammar makes tokens in Aiden: Settings > People & tokens (a Read and a Write token for each child). No `AIDEN_READ_TOKEN`? Use `AIDEN_TOKEN` for reading too.
  - `Advisor/FATHER_REQUESTS.md` is an archive now. Read it for history only; never add to it.
- **D-013 Just deploy (2026-12-23).** When work Ammar asked for is finished and tested, merge it and put it live on the homelab (this child's `deploy\deploy.ps1`) without asking again. These apps are only for Ammar, and Ammar likes to move fast.
  - **The one exception is Ammar's data.** If a deploy could delete, lose, change or stop keeping any saved data (a new storage format, a moved or replaced volume, a clean-up, an import that overwrites), stop first. Tell Ammar what would happen to the data and wait for a yes. Harming data is never the goal, so look for a way that keeps it all.
  - Deploy only this child, check that it is up afterwards, and then tell Ammar it is live (D-003).
  - If Ammar said "not yet" about deploying something, that still holds until Ammar says go.
