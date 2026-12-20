---
name: end-session
description: Save the current session's state to the notes space so it can be resumed later. Use when the user says end session, wrap up, save where we are, stopping for now, or /end-session.
---

# End session

Writes what matters from this session into the project's notes so `resume-session` can restore it next time.

## Notes root

`C:\Users\cjwya\OneDrive\Documents\Claude\notes`
(Git Bash / WSL: `/c/Users/cjwya/OneDrive/Documents/Claude/notes`)

Layout and routing rules are in `ROUTING.md` at the root. Follow them.

## Steps

1. **Identify the project** this session worked on (the one resumed, or ask). If the session touched more than one, save each.
2. **Gather from the conversation:**
   - What was done, and any results or measurements
   - Decisions made, and who made them (the user's choice vs. a suggestion they haven't adopted)
   - Things the user created (lyrics, code, plans), in their words
   - Feedback the user gave about how to work with them (tone, pacing, format)
   - Open questions and unfinished threads
   - The agreed next step or homework
3. **Write the journal entry**: `projects/<slug>/journal/YYYY-MM-DD.md`. If the file exists, append a new `## Session (HH:MM)` section. Keep it short and factual: what happened, not a transcript.
4. **Update `STATE.md` in place** (read it first, then edit; don't rewrite blindly):
   - `Last updated:` date
   - **Current status**: replace with the current truth
   - **Next steps**: replace; remove done items
   - **Open threads**: add new ones, remove resolved ones
   - **Key facts & decisions**: add durable ones only
   - **How we work**: add any working-style feedback the user gave
   - Keep STATE.md under about 150 lines. Move detail that's only historical into the journal.
5. **New durable docs** (a song draft, a design doc, a reference): create them in the project folder (or its subfolder per ROUTING.md) and add a row to STATE.md's **Docs** table.
6. **Update `ROUTING.md`**: the project's row (status, last session date). Add a row if the project is new.
7. **Confirm** to the user in 3–5 lines: what was saved and where, and the next step on record. Ask if anything should be added.

## Rules

- Record what the user said or decided. Your own suggestions go in as suggestions, clearly marked, or not at all.
- Never save passwords, keys, account numbers or other secrets.
- Don't paste copyrighted lyrics or long passages from other people's work. Refer to them by title.
- Prefer editing over appending. Notes that only grow become useless.
- If a write fails, tell the user what didn't get saved.
