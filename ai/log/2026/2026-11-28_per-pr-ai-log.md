# AI usage log: per-pr-ai-log

## [2026-11-28 18:35 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At N. A. Frissell's direction, move the AI usage log to one file per
  pull request. Every pull request appending to the single `ai/ai_usage_log.md` made any two
  open pull requests conflict ("Is there a way to fix our workflow to avoid this constant merge
  conflict issue? Maybe spread the AI log across individual files"; "Make the change in the
  ai_project_template, then sync it here").
- **Sections/Files Affected**: `.claude/commands/commit.md` (steps 5 to 7); `ai/show_log.py`
  (new); `ai/ai_usage_log.md` (header note); `.claude/hooks/template_check.sh` (ignores
  `ai/log/`); `.claude/commands/template-sync.md`; `CLAUDE.md`; `.claude/rules/ai-governance.md`;
  `.claude/rules/grant-management.md`; `README.md`; this file, the first per-PR log file.
- **Nature of Contribution**: Code generation and edit.
- **Human Review Status**: Pending review
- **Git Hash**: 380c926, branch `per-pr-ai-log`
