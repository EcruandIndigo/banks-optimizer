# Banks Optimizer

A Codex skill for timed, multi-agent optimization. Pick a task, define a metric and set a time limit. Review the proposed team, then compare each experiment with the baseline.

![Illustrative import report with a proposed query reduction and a rejected cache change](.github/import-example.png)

This example uses invented data. A batched lookup reduces the query count in the example. The cache experiment takes longer, so the report marks it rejected. Each row has its own scale.

**Requirements** · Codex with child-agent support, Python 3.10+ and Pillow 9.1+ for charts. A four-researcher review typically uses 15–17 delegates overall. Check the team budget before approving a run.

## Install in a Codex project

From the project root, use Node.js and the [skills CLI](https://github.com/vercel-labs/skills). The first command lists the available skill. The second installs it in this project.

```sh
npx skills add EcruandIndigo/banks-optimizer --list
npx skills add EcruandIndigo/banks-optimizer -a codex --skill banks-optimizer
```

Prefer a manual install? [Download the v1.0.0 ZIP](https://github.com/EcruandIndigo/banks-optimizer/releases/download/v1.0.0/banks-optimizer-v1.0.0.zip), extract it and place the `banks-optimizer` folder in `.agents/skills/`. For all projects, use `~/.agents/skills/` instead. Choose one location and back up an existing copy before replacing it.

Start a new Codex session in your project.

## Set up chart rendering

The charts try SF, Arial and DejaVu Sans in that order. To isolate the rendering dependencies, create a virtual environment and install Pillow there.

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

---

**Related tools** · [Maximum Effort](https://github.com/EcruandIndigo/maximum-effort) · [Dr. Codex](https://github.com/EcruandIndigo/dr-codex) · [All six projects](https://github.com/EcruandIndigo#readme)
