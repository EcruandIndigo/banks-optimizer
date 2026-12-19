# Banks Optimizer

Banks Optimizer is a Codex skill for testing improvements to a specific task under a time limit. It shows a team map before dispatch, asks you to confirm the duration, and compares the original result with each proposed change.

## Install

Download [banks-optimizer-v1.0.0.zip](https://github.com/EcruandIndigo/banks-optimizer/releases/download/v1.0.0/banks-optimizer-v1.0.0.zip) and extract it. Put the extracted `banks-optimizer` directory under `~/.codex/skills/`. If you have a previous version, move it to a backup outside the skills folder first. To roll back, restore that backup in its place.

From a checkout you can also run these commands from the repository root. The copy stops if that destination already exists.

```sh
mkdir -p "$HOME/.codex/skills"
dest="$HOME/.codex/skills/banks-optimizer"
test ! -e "$dest" && test ! -L "$dest" && cp -R skills/banks-optimizer "$dest"
```

Start a new Codex session with native child-agent support. Use Python 3.10 or later with Pillow 9.1 or later and a working system font. The charts try SF, Arial and DejaVu Sans in that order. For an isolated rendering environment, create a virtual environment and install Pillow there.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "Pillow>=9.1"
```

Tell Codex which interpreter to use if Pillow is outside the default environment. The budget and admission commands work with the Python standard library alone.

## Run a review

> $banks-optimizer Review the import pipeline for 20 minutes. Focus on efficiency. Measure calls per import. Use 4 researchers and keep the review read-only.

The skill asks for duration confirmation even when your request includes a time. The clock covers research, review and reporting. Without a focus it splits work equally across six areas. Without a count it starts with eight researchers. A whole-run ceiling includes the two five-person panels, one to three independent critics and nine additional agents for each unresolved issue. Four researchers normally need 15–17 delegates in total.

The final chart distinguishes proposed changes from retained ones. Each row has its own scale. A diamond marks a nonzero bar too short to read. Keep raw evidence, approved revisions and agent identities in a private run directory.

## Verify a checkout

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

The tests use local fixtures. They check plan replacement, approval and budget boundaries, input validation, page cleanup, font fallback and chart rendering. They do not dispatch real agents.

[Skill and source credits](skills/banks-optimizer/SKILL.md) · [Helper commands](skills/banks-optimizer/references/charts.md) · [Review protocol](skills/banks-optimizer/references/review.md)
