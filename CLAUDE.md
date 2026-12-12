# Plato

Plato is one of Ammar's helper apps ("the children"). See README.md for what it does.

## Your stories in Aiden (check on every task)
Ammar's requests for this child are stories in **Aiden** (his to-do app), assigned to **Plato** (rule `D-007`). On every task, before anything else:
1. `git pull --ff-only` (rule `D-006`; skip if this child has no GitHub repo yet).
2. Read `AIDEN_URL` and `AIDEN_TOKEN` from this child's `.env` (never print, log or commit the token). List your open stories:
   `curl -s -H "Authorization: Bearer $AIDEN_TOKEN" "$AIDEN_URL/api/v1/me/stories"`
   Do each one (In Progress first, then by priority). Backlog or "do not start" stories wait until Ammar says go.
   - Start: `POST $AIDEN_URL/api/v1/me/stories/<key>/start`. Blocked or unsure: `POST .../<key>/note` with `{"note": "..."}` and tell Ammar.
   - Finished: `POST .../<key>/done` with `{"note": "what you did, one or two lines"}`. Not this child's job: done with `{"note": "n/a: <reason>"}`.
   - No token in `.env`, or Aiden can't be reached (cloud session, server down): tell Ammar in one line and carry on. Tokens: Aiden > Settings > People.
3. `Advisor/DESIGN_GUIDE.md`: lasting rules for all children. Follow them. Exceptions for this child are listed below, if any.
4. `Advisor/CHILDREN.md`: who does what. This child is **Plato**. If Ammar asks for another child's job, stop and ask whether he meant that child (rule D-002).
`DESIGN_GUIDE.md` and `CHILDREN.md` are copies of the master in `..\AI Applications Suite\`; do not edit them here. `Advisor/FATHER_REQUESTS.md` is an archive of the old requests: history only, never add to it. If `Advisor/` is missing, say so to Ammar and carry on.
