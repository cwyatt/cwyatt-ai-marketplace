# cwyatt-ai-marketplace

Personal Claude plugin marketplace.

| Plugin | Contents |
| --- | --- |
| `guitar` | Skills: guitar-lesson, song-workshop, fretboard-trainer, jam-track, analyze-take |
| `sessions` | Skills: resume-session, end-session. Hook: SessionStart loads the notes index (Claude Code only) |

## Install

Claude Code (terminal or desktop Code tab):

```
/plugin marketplace add cwyatt/cwyatt-ai-marketplace
/plugin install guitar@cwyatt-ai-marketplace
/plugin install sessions@cwyatt-ai-marketplace
```

Claude app (Chat / Cowork): Plugins > Add > Add marketplace > `cwyatt/cwyatt-ai-marketplace`.

## Updating

Edit, commit, push. Plugins have no `version` field, so installs track commits.
Run `/plugin marketplace update cwyatt-ai-marketplace` (or turn on auto-update in `/plugin` > Marketplaces).

Validate before pushing: `claude plugin validate .`