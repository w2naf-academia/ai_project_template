# /commit — AI-Assisted Commit Workflow

Use this command any time you finish a substantive AI-assisted work session.

This workflow handles flat repos (no submodules), single-submodule repos (e.g., Overleaf only), and multi-submodule repos. Submodules are auto-detected from `git submodule status`.

## Steps

### 1. Get the current timestamp
```bash
date
```
Use this exact output — never estimate the date/time.

### 2. Identify all changes
Check status across the main repo and every submodule:
```bash
git status
git submodule foreach 'git status'
```

Show diff summaries:
```bash
git diff --stat
git submodule foreach 'git diff --stat'
```

If `git submodule foreach` produces no output, the repo has no submodules — proceed without them.

### 2b. Check the curated record is included
Every memo, note or report PDF this session produced or changed is staged alongside its source
and was rebuilt from the source being committed. Bulk generated output (figure batches, plot
sets, galleries, image compilations) is not staged; see `CLAUDE.md`.

### 3. Ask the user for session purpose
Draft a purpose of this session for the AI log. Show it to the user, and ask them to confirm.

### 4. Draft the AI usage log entry
Use this format. Use the **actual running model ID** in the Tool field (e.g., `claude-opus-4-7`), not a placeholder.

```
## [YYYY-MM-DD HH:MM TZ]
- **Tool**: Claude (Anthropic), <actual-model-id>
- **Session Purpose**: [user's description]
- **Sections/Files Affected**: [list changed files and sections]
- **Nature of Contribution**: [Draft / Edit / Analysis / Code generation / Research / etc.]
- **Human Review Status**: [Reviewed and verified / Partially reviewed / Pending review]
- **Git Hash**: [fill in after committing]
```

Present the draft to the user. Wait for confirmation or corrections.

### 5. Add the entry to this branch's log file
The log keeps **one file per pull request**, so that two open pull requests never edit the same
file and never conflict over the log:
```
ai/log/<YYYY>/<YYYY-MM-DD>_<branch>.md
```
The date is the day the branch's first entry is written, and `<branch>` is the feature branch
from step 6. Choose the branch name before writing the file. If the file does not exist yet,
create it with a one-line heading, `# AI usage log: <branch>`, then the entry. If the branch already
has a file (a later session on the same pull request), append the entry to it. Never add entries
to `ai/ai_usage_log.md`: it holds the log's header and the entries made before per-PR files.
`python3 ai/show_log.py` prints the whole log, old and new, in time order.

### 6. Every repo with changes: feature branch, commit, push the branch, open a PR
Nothing is committed directly to `main`, in this repo or any submodule. Work the submodules
first, then the main repo. For each repo with changes, propose a short kebab-case branch name
with the commit message and wait for the user's approval. Then:
```bash
git -C <repo> fetch
git -C <repo> switch -c <topic> origin/main     # uncommitted changes carry over to the branch
git -C <repo> add <files>
git -C <repo> commit -m "[AI-assisted] <description>"
git -C <repo> push -u origin <topic>
gh pr create --draft --repo <owner>/<repo> --base main --head <topic> --title "..." --body-file <file>
```
If the repo is already on a feature branch whose PR is still open **for this same change**, add
the commit there and push it; do not open a second PR. If it is on some other branch, say so and
ask before branching.

The PR body says what changed and why, references the tracking issue, links the companion PRs
in the other repos of the same change, and ends with an AI attribution line. Pushing the feature
branch, opening the PR and pushing further commits to it are standing permission once the user
has approved the commit. **Never push `main`. Never merge**: a human reviewer reviews and merges. A repo
whose remote cannot host a PR (an Overleaf project, say) is outside this step; ask.

**Open every PR as a draft; only a human marks it ready.** Never run `gh pr ready` unless the
user asks for that PR. Leave the word "draft" out of PR titles, bodies, commit messages and what
you tell the user: GitHub shows the status. **Every time you create a PR or push to one, give
the user its URL** with one line: "After you review, click **Ready for review** at the bottom of
the PR, then merge." If a PR has already been marked ready and you push a substantive new commit,
return it to draft with `gh pr ready --undo`; the log hash update and a merge of `main` made only
to resolve a conflict are exempt.

In the main repo, stage the branch's log file (`ai/log/...`) with the other changed files. **Do not stage a
submodule pointer that names an unmerged branch commit.**

A brand-new repository whose remote has no `main` yet is the one exception: its first commit
seeds `main`. Ask before that push.

### 7. Fill in the git hash(es)
```bash
git log --oneline -1
```
Update the entry's **Git Hash** field, in the branch's log file, with the branch commit and PR
for each repo (e.g.
`main-repo=abc1234 (PR owner/repo#5), sub=def5678 (PR owner/sub#3)`). Commit that on the same
branch with a plain message without the `[AI-assisted]` prefix, such as
`Update AI usage log with git hashes`, and push it. Give the user the PR URL again (step 6).

That is the last log update for this change, and it never needs a PR of its own. Because the
entry lives in the branch's own file, merging `main` into the branch never conflicts over the log. A merge commit
keeps every branch SHA, so the recorded hash stays valid after the merge. If a PR is squash- or
rebase-merged, its branch SHAs no longer exist: correct them to the merged SHA in that
branch's log file, on the next branch you open.

### 8. After a submodule PR merges: bump the pointer
```bash
git -C <sub> switch main && git -C <sub> pull --ff-only && git -C <sub> branch -d <topic>
git add <sub> && git commit -m "Bump <sub> to merged PR #N"
```
Make that commit on the main repo's feature branch: the still-open PR for the same change if
there is one, otherwise a new branch and PR. The pointer-bump commit is this repo's record of
the merged submodule SHA; the log needs no further update.

### 9. Pushing
Never push `main`. The feature-branch pushes above are the one standing exception; ask before
any other push. Fetch and verify the remote state first, push fast-forward only, never
force-push, never hard-reset.

With submodules, **push the submodule before the parent**. A parent that reaches GitHub ahead
of its submodule looks correct on the machine that pushed it and breaks for everyone who clones.
Verify first:
```bash
git -C <submodule-path> branch -r --contains HEAD   # empty output = local only; push it first
```

## Notes

- The `[AI-assisted]` prefix applies only to commits whose content was produced or substantially shaped with AI assistance. Pure human edits (e.g., the user manually fixes a typo or rewords a sentence) should NOT carry the prefix.
- Commit submodules with their own `[AI-assisted]` prefix when their content is AI-assisted, separately from the main-repo pointer-bump commit.
- Use `git add <specific-files>` rather than `git add -A` or `git add .`, to avoid accidentally staging untracked artifacts (build outputs, credentials, large binaries).
