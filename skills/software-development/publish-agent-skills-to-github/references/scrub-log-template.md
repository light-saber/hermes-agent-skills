# Scrub log — `<scrub-name>`

Date: <YYYY-MM-DD>
Source: `~/.hermes/skills/` → scratch `~/scratch/<scrub-name>/` → public repo `<owner>/<repo>`
Repo commit: <SHA>
Parent agent: Momo (Hermes Agent)
User / packager: light-saber / GitHub `light-saber`

## Privacy grep anchors used

```bash
# (paste the actual ANCHORS=... line that returned hits or confirmed zero)
```

## Grep round 1 — raw hits

| File | Line | Matched text | Action taken |
|---|---|---|---|
| `path/to/file.md` | 42 | "Sachin" | REPLACE → `<user>` |
| `references/foo.md` | 12 | "Brigade Nanda Heights" | REPLACE → `<property>` |
| `references/portfolio-blank.md` | — | entire file references portfolio | EXCLUDE-FILE |
| | | | |

## Grep round 2 — after rewrites

(Paste the actual `git diff --name-only origin/main..HEAD | xargs grep -nE ...` output here. Expected: empty.)

## Manual rewrites (prose, not caught by grep)

### `path/to/prose-file.md`

Original:
> I escalated to the COO of Brigade Group via escalations@brigadegroup.com. They responded with the standard "we have noted, allow us some time" template.

Rewritten:
> I escalated to the executive office of the property developer. They responded with a generic "we have noted, allow us some time" template.

Reason: named individual + named company + named email address were all personal-context leaks even though the workflow was useful.

### `another-file.md`

…

## Excluded files (full files removed)

| Path | Reason |
|---|---|
| `personalized-assistance-profile/SKILL.md` | By definition your personalized profile |
| `delegate-vs-cron-routing/SKILL.md` | Tightly coupled to your specific sub-agent decisions |
| `references/indian-bank-expense-format.md` | Bank statement format hints tied to your account |
| … | |

## Bundled skills excluded (upstream, not yours)

List from `~/.hermes/skills/.usage.json` entries with `created_by: null`:

- (paste the list of 102 bundled skill paths)

## Final verification

```bash
# Empty output expected:
git diff --name-only origin/main..HEAD | xargs grep -nE "$ANCHORS" 2>/dev/null

# Repo metadata confirmed:
gh repo view <owner>/<repo> --json name,description,visibility,license
# → visibility:public, license:MIT, description:"..."
```

## Result

- Skills published: <N>
- Skills excluded: <M>
- Personal-context leaks after scrub: 0
