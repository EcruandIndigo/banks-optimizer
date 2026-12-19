# Allocation and evidence charts

Use the local `scripts/run.py` from the installed skill. Only chart rendering needs Pillow. The budget check works with the Python standard library. It never spawns agents or changes the target. Preflight an existing interpreter with `from PIL import Image, ImageDraw, ImageFilter, ImageFont` and check `Image.Resampling.LANCZOS`. The helper uses the Mac system font with Arial or DejaVu Sans as fallbacks. Use a unique private working directory outside the target. Paths below assume `PY` is that interpreter, `RUN` is the absolute script path and the working directory is the new run directory.

Keep both PNGs dark. Use frosted, translucent panels for summaries, flat colors for chart marks and a symbol plus a label for each outcome. Check text contrast against the final background at 4.5:1 or higher. This static treatment adapts Apple's guidance on [materials](https://developer.apple.com/design/human-interface-guidelines/materials), [Dark Mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode) and [charts](https://developer.apple.com/design/human-interface-guidelines/charts).

## First call

```sh
"$PY" "$RUN" team opening --task "Catalog import"
"$PY" "$RUN" team revised --task "Catalog import" --focus "Efficiency" --agents 4 --cap 24
```

For an exact whole-run total T of at least 12, record that intent in the contract and set both `--agents` to T minus 11 and `--cap` to T. For example, exactly 20 uses `--agents 9 --cap 20`. A maximum of 20 uses only `--cap 20` and normally starts eight researchers. Check the final count against the original request.

Use an existing private parent directory. Each output directory must be new and private, with a single writer. Use unique unpadded focus names. Canonically equivalent Unicode spellings count as one name. The renderer announces success after the entire batch completes. On a handled error it removes only its own files. Correct the input and retry at the same path if the directory is gone. After a crash or if anything remains, preserve the contents and use a new path. Repeat `--focus` for multiple lenses. For explicit integer ratios, use one uniquely named subquestion per equal unit of the ratio, reduced to lowest terms. Keep full names and mappings in the ledger. If a label is too long, shorten the display version without changing meaning. Verify non-Latin glyphs or use a compatible local renderer.

Pass the requested agent count as `--agents` for researchers. Use `--cap` only for an explicit whole-run limit. Show every `team-*.png` inline before dispatch. Keep emitted page order for both charts, or sort by numeric suffix. Alphabetical sorting puts page 10 before page 2. Each equal-length band is one equal share of the research budget. Segments follow ascending agent IDs. For dense rows use the printed range and `plan.json`. A range A2–A4 gives A2 its first units, A4 its last units and A3 the full K. If first and last match, use first units only. The default yields eight work units per pillar and six per researcher. The total is conditional on issues and review cycles. Disclose separate host capacity and any cap. No cap means no *user-specified* ceiling. Check real limits.

## Check the confirmed team

`team` emits the plan digest and the full team after every page has been saved. Check the preview against the request. At confirmation save the directory name, digest from that preview and original Unix deadline together in the private contract. Only the coordinator updates the current record. Keep it outside any directory the trial can change.

Load `REVISION`, `APPROVED_SHA256` and `DEADLINE` from that record. For example, after approval of the second preview above, `REVISION` is `revised`. Use actual expected seconds for the next slice and a nonnegative reserve for all later mandatory work. In this example one isolated issue requires all nine attempts.

```sh
"$PY" "$RUN" admit "$REVISION/plan.json" --revision "$REVISION" \
  --approved-sha256 "$APPROVED_SHA256" --deadline "$DEADLINE" \
  --seconds "$NEXT" --reserve "$LATER" --issues 1 --critics 1 --extra 0
```

Require exit zero. Check authorization and the current revision immediately before acting. Use only the final JSON line returned by `admit`, which parses the same bytes it checked. Never compute an approval from the candidate at dispatch. A digest cannot grant permission. If the file, its formatting or the revision changes, stop. Restore exactly the currently approved version if still authorized, or show a fresh preview and confirm it. A revision within a run keeps the original deadline.

For projections, `guard` accepts a generated plan or just `agents` and `cap` with the same budget flags. It never issues a dispatch snapshot. A successful projection leaves approval unverified.

Use cumulative projected unique issue count, total critic cycles including the upcoming review, and extra actual or required replacement IDs. Do not count the current cohort twice. Before every dispatch, compare the plan, original deadline and projected totals with the contract and actual receipts. Include failures and replacements. Honor any tighter host limit. The command cannot detect omitted issues or a reset deadline. A nonzero exit stops admission. This is a point-in-time check. It cannot enforce a timer, grant authority or verify outcomes.

## Results

Write a redacted JSON record from actual evidence. Include only the documented fields, plus an optional text `caption`. Keep private IDs and extra metadata outside the file. Check every free-text value for sensitive content before sharing. Duplicate JSON fields are rejected at all levels. Illustrative **incomplete** record below shows the field names. Use distinct stable aliases for admitted child IDs, counted once, including interrupted workers. Recalled members stay under Solution. Use printable, unpadded aliases and nonblank printable text for evidence references. Verify each alias maps to exactly one distinct admitted ID, check that no admission is missing, and open each cited source to confirm the claim. Keep this mapping and the raw evidence private.

```json
{
  "task": "Catalog import",
  "tag": "EXAMPLE   /   PARTIAL RUN",
  "agents": {"Research":["A1"],"Ralph":[],"Solution":[],"Plan":[],"Critics":[]},
  "results": [
    {"change":"Batch lookup","measure":"Queries per import","before":80,"after":4,"state":"Proposed","evidence":"trials.jsonl #2"},
    {"change":"Cold start","measure":"Elapsed ms","before":null,"after":null,"state":"Open","evidence":"trials.jsonl #3"}
  ]
}
```

```sh
"$PY" "$RUN" report results.json outcome
```

Use a neutral tag such as “Measured results” or “Partial run”. Use one row per material change or finding, with units, provenance and disposition. States are `Kept`, `Rejected`, `Open`, `Unchanged`, `Verified` and `Proposed`. Compare original and final for retained changes. Clearly identify rejected or proposed trial values as such. Each pair shares a scale including zero. A diamond below a bar marks a nonzero value that spans two pixels or fewer. The printed number remains authoritative. Check that both values use the same units. Never compare bar lengths between rows. For a qualitative or unavailable comparison use two nulls and a concrete categorical outcome. Include the verified evidence or missing check in the linked record. No work completed still needs a truthful open row. Never plot an invented gain.

**10:1 rule** — Favor charts over prose. The helper compares a conservative geometric estimate of filled data-bar area to the optional `caption` text bounding box per page, excluding labels, diamonds, whitespace and decoration. Default to no narrative inside the chart. If the check fails shorten or remove the caption. A ratio cannot prove quality. Require meaningful visual encoding of each result, inspect every `results-*.png` at delivery size and reconcile it to raw evidence. If any page has no numeric result pair, omit the shared caption. A measured zero pair counts as a measurement. A staffing bar alone never permits a caption. Provide accessible alt text, a concise status and links. Never hide a material caveat to improve the ratio.

Start each fresh critic with a neutral wait-for-artifacts brief so its real ID can be included before rendering. Then send the immutable images and evidence to that critic. If a renderer is missing, use an available local equivalent with the same chart and evidence checks. If actual images cannot be produced and inspected, report the gap. A text table or an unrendered diagram alone is insufficient.
