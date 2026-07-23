---
name: publish-agent-skills-to-github
description: "Publish a curated subset of personal agent-created skills (Hermes, Claude Code, Codex, OpenCode) to a public GitHub repo with privacy scrubbing. Drops into a single skills/ directory anyone can clone and load."
version: 1.0.0
author: Momo (Hermes Agent)
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [git, github, publishing, skills, privacy, scrub, public-repo, open-source, catalogs, awesome-list]
    related_skills: [pre-public-commit-audit, plan, github-pr-workflow, static-site-to-github-pages]
---

# Publish Agent Skills to GitHub

Publish a *curated, scrubbed* subset of personal agent-created skills to a **public** GitHub repo. The output is a `skills/` directory of SKILL.md files any agent (Hermes, Claude Code, Codex, OpenCode) can clone and load directly. Like an `awesome-LLM-apps` list, but the items are drop-in skills, not app demos.

## When to use

- The user has accumulated agent-created skills (`~/.hermes/skills/`, `~/.claude/skills/`, etc.) and wants to share them publicly
- The user says "publish my skills," "open-source my agent setup," "share my Hermes config," "make a portfolio repo"
- The user references `awesome-LLM-apps`-style catalogs
- The user wants the **actual skill source**, not just a description/showcase

## When NOT to use

- For bundled/hub-installed upstream skills — they're not yours to redistribute
- For pure markdown documentation sites — use `static-site-to-github-pages` instead
- For application code projects — use `CodeForge` or a Claude Code handoff
- For private-only sharing — use a private repo and skip the privacy-scrub phase

## Workflow

### Phase 0 — Pre-flight (5 min)

1. **Identify YOUR skills** — separate agent-created from bundled:
   - Hermes: `~/.hermes/skills/.usage.json` has `created_by` field. Filter for `"agent"`.
   - Other agents: parse frontmatter `author:` field. Yours will be `<you>` / `<your-agent-name>`; bundled skills typically have `community`, `Teknium`, `Nous Research`, vendor names, or no author.
2. **Build the exclusion list** — anything tied to *your* accounts, contacts, or data:
   - Specific bank/broker/hospital/insurer/school names
   - Personal identifiers (PAN, Aadhaar, UHID, account IDs, phone, email)
   - Network identifiers (Tailscale tailnet, MAC hostnames, internal IPs)
   - Chat platform IDs (Discord/Telegram channel/thread/message IDs you own)
   - Subscription tier identifiers (provider-specific model names that pin you to a tier)
   - Worked examples with your data (portfolio files, bank statement formats, personal case files)
3. **Confirm with the user** before creating the repo. Show the inclusion/exclusion lists.

### Phase 1 — Repo scaffold (10 min)

```bash
gh repo create <owner>/<name> --public --license MIT --clone
cd <name>
touch LICENSE README.md CONTRIBUTING.md .gitignore
mkdir -p skills
git add . && git commit -m "chore: initial scaffold" && git push -u origin main
```

Use `templates/README.md` (in this skill) as the README starter. Populate it after Phase 3.

### Phase 2 — Privacy scrub (45 min, LOAD-BEARING)

> **Do not skip. Do not push before completing this phase.**

1. **Stage to scratch dir** — never work on the live `~/.hermes/skills/`:
   ```bash
   mkdir -p ~/scratch/<scrub-name>
   rsync -a --exclude='.archive' --exclude='.hub' --exclude='.curator_backups' \
     --exclude='.curator_state' --exclude='.usage.json*' --exclude='.lock*' \
     ~/.hermes/skills/ ~/scratch/<scrub-name>/
   ```
2. **Run the privacy grep** — load `pre-public-commit-audit` skill. Extend its grep with personal-context anchors (chat IDs, network identifiers, model tier names, etc.). Use `references/per-user-context-anchors.md` as your anchor table starter.
3. **Categorize each hit**:
   - **REPLACE** with `<redacted>` placeholder (use generic context-anchors: `<user>`, `<bank>`, `<property>`, `<hospital>`)
   - **KEEP-AS-PATTERN** — file teaches a workflow but has personal examples: rewrite the example, keep the structure
   - **EXCLUDE-WHOLE-FILE** — entire file is personal-context: move to `~/scratch/<scrub-name>-EXCLUDED/`, do not publish
4. **Build scrubber** — small Python script applying substitution rules. Verify zero grep hits after running.
5. **Manual review of edge cases**:
   - Prose like "I escalated to the COO of X" needs rewriting to "I escalated to the executive office"
   - Scripts in `scripts/` subdirs: separate grep for `os.environ`, hardcoded URLs, `/Users/`, your name/email
   - `references/` files often have worked examples with real data — rewrite or exclude
6. **Document rewrites** in `~/scratch/<scrub-name>-SCRUB_LOG.md` (see `references/scrub-log-template.md`).
7. **Re-run grep** — must return zero before Phase 3. If it returns hits, fix and re-verify. Iterate up to 2 times.

### Phase 3 — Copy + index (30 min)

```bash
rsync -a ~/scratch/<scrub-name>/ /path/to/repo/skills/
```

Generate the README catalog. Walk `skills/*/SKILL.md`, extract frontmatter `description` field, emit a markdown table:

```bash
python3 references/catalog-generator.py skills/ >> /tmp/catalog.md
```

Insert the catalog table into README.md between the "How to use" and "Provenance" sections.

Commit and push:
```bash
cd /path/to/repo
git add skills/ README.md
git commit -m "feat: add <N> scrubbed skills (<M> excluded for personal context)"
git push
```

### Phase 4 — Validation (15 min)

```bash
# Fresh clone smoke test
gh repo clone <owner>/<name> /tmp/test-clone
echo "Categories: $(ls /tmp/test-clone/skills/ | wc -l)"
echo "SKILL.md files: $(find /tmp/test-clone/skills -name SKILL.md | wc -l)"

# Re-run privacy audit on the actual published HEAD
cd /tmp/test-clone
git diff --name-only origin/main..HEAD | xargs grep -nE "<PERSONAL_PATTERNS>" 2>/dev/null
# Expected: empty output (zero hits)

# Repo metadata
gh repo view <owner>/<name> --json name,description,visibility,license
# Expected: "visibility":"public", "license": key, "description" matches intent
```

Report all 4 outputs back to the user before considering the task done.

## Files in this skill

- `references/catalog-generator.py` — extract SKILL.md frontmatter → markdown table
- `references/per-user-context-anchors.md` — substitution table starter (expand with your personal anchors)
- `references/scrub-log-template.md` — template for documenting manual rewrites
- `templates/README.md` — starter README with structure (How to use / Compatibility / Catalog / Provenance)

## Pitfalls

- **Don't copy files directly from `~/.hermes/skills/` into the repo.** Always rsync to scratch first — you'll be making edits and you don't want them touching your live config.
- **Repo MUST be public.** Default `gh repo create` without `--public` makes it private. You can `gh repo edit --visibility public` later, but start with the flag.
- **Some "agent-created" skills are too personal** — `personalized-assistance-profile`, banking tools tied to your account, anything with worked examples from your data — exclude these, don't try to scrub them.
- **Bundled skills must be excluded.** Anything with `created_by: null` in `.usage.json`, or `author:` indicating upstream provenance (`community`, `Teknium`, `Nous`, `Orchestra Research`, vendor names).
- **Scripts in `scripts/` subdirs need separate scrub.** The grep handles `.md`; check `.py`, `.sh`, `.ts`, `.js` separately with `os\.environ|getenv|/Users/|api_key.*=`.
- **Re-do the validation grep on the actual pushed HEAD.** Different file paths, different audit surface than the scratch dir.
- **Don't push to an existing repo by accident.** Verify `gh repo view <owner>/<name>` matches the intended target before any push.
- **AI agent credentials.** If any skill's `scripts/` references real API keys or token fingerprints, exclude the file. A `secret_fingerprint: "sha256:..."` is not a secret itself, but combined with the source it identifies the credential set.

## Estimated total time

- Phase 0: 5 min
- Phase 1: 10 min
- Phase 2: 45 min (load-bearing, may iterate)
- Phase 3: 30 min
- Phase 4: 15 min

**~1h 45m** of focused work. First scrub iteration typically misses 2–3 things; budget 2 rounds.

## Related

- `pre-public-commit-audit` — private; load this before Phase 2. Its extended-anchor section is the canonical expansion point for personal patterns.
- `plan` — write implementation plan first if the publish is non-trivial (e.g. skills spanning multiple providers).
- `github-pr-workflow` — protect `main` branch after the initial push so all future edits go through PRs.
- `static-site-to-github-pages` — alternative output format: a rendered docs site rather than a skills catalog.