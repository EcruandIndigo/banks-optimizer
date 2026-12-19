"""Local allocation, admission checks and evidence charts. Codex owns actual dispatch."""
import argparse
from contextlib import ExitStack, contextmanager
import errno
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import time

PILLARS = ["Direction & Architecture", "Quality & Reliability", "Safety & Trust",
           "Delivery & Performance", "Skills, Reuse & Automation", "Evidence & Validation"]
BLUE = "#72cbff"
COLORS = [BLUE, "#ae9aff", "#ffbc71", "#6ee0d2", "#ff92bb", "#a4db7c"]
INK, SUB, PAPER, TRACK = "#f5f7fc", "#c1c9d7", "#0c0d12", "#30333d"
STAGES = ["Research", "Ralph", "Solution", "Plan", "Critics"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive(n):
    if int(n) < 1:
        raise argparse.ArgumentTypeError("Use a positive whole number")
    return int(n)


def validate_cap(cap):
    require(cap is None or (type(cap) is int and cap > 0), "Invalid delegate ceiling")


def demand(n, issues=0, critics=1, extra=0):
    require(all(type(x) is int for x in (n, issues, critics, extra)), "Agent counts must be integers")
    require(n > 0 and issues >= 0 and 1 <= critics <= 3 and extra >= 0, "Invalid counts")
    return n + 9 * issues + 10 + critics + extra


def unique_fields(items):
    data = dict(items)
    require(len(data) == len(items), "Repeated JSON field")
    return data


def valid_text(value):
    return isinstance(value, str) and value.isprintable() and bool(value.strip())


def make_plan(task, n, cap, labels):
    require(valid_text(task), "Use a printable task name")
    require(all(valid_text(s) and s == s.strip() for s in labels), "Use unpadded focus names")
    validate_cap(cap)
    minimum = demand(n)
    return dict(task=task, agents=n, cap=cap, units_per_agent=len(labels),
                units_per_focus=n, allocation=allocation(n, labels), minimum=minimum)


def validate_full_plan(plan):
    rows = plan["allocation"]
    require(isinstance(rows, list) and rows, "Supply a complete generated plan")
    expected = make_plan(plan["task"], plan["agents"], plan["cap"], [r["label"] for r in rows])
    # JSON preserves distinctions that Python equality loses, e.g. True, 1 and 1.0.
    require(json.dumps(plan, sort_keys=True) == json.dumps(expected, sort_keys=True),
            "Reconcile plan with the approved team")


def fingerprint(raw):
    from hashlib import sha256

    return sha256(raw).hexdigest()


def admit(path, revision, approved_sha256, deadline, seconds, reserve, issues=0, critics=1, extra=0):
    """Consume the coordinator's current approval. Hand off only this validated snapshot."""
    require(revision and path.parent.name == revision, "Wrong team revision")
    raw = path.read_bytes()
    require(fingerprint(raw) == approved_sha256, "Plan differs from the confirmed revision")
    plan = json.loads(raw, object_pairs_hook=unique_fields)
    require(isinstance(plan, dict) and "allocation" in plan, "Admission requires a full plan")
    guard(plan, deadline, seconds, reserve, issues, critics, extra)
    return plan


def guard(plan, deadline, seconds, reserve, issues, critics, extra):
    require(all(type(v) in (int, float) and math.isfinite(v) for v in (deadline, seconds, reserve))
            and seconds > 0 and reserve >= 0, "Invalid time budget")
    total = demand(plan["agents"], issues, critics, extra)
    if set(plan) != {"agents", "cap"}:
        validate_full_plan(plan)
    cap = plan["cap"]
    validate_cap(cap)
    require(cap is None or total <= cap, f"Need {total} distinct delegates, cap {cap}")
    left = deadline - time.time()
    require(left >= seconds + reserve,
            f"Only {left:.1f}s left for work and review, short by {seconds + reserve - left:.2f}s")
    print(f"Projected delegates {total} | remaining {left:.1f}s | reserved {reserve:g}s")


def distinct_names(names):
    from unicodedata import normalize

    return len({normalize("NFC", a) if isinstance(a, str) else a for a in names}) == len(names)


def allocation(n, labels):
    # Intersect each lens's N units with agents' K-unit intervals.
    k = len(labels)
    require(n > 0 and k > 0 and distinct_names(labels), "Use distinct focus labels")
    rows = []
    for i, label in enumerate(labels):
        start, end = i * n, (i + 1) * n
        first, last = start // k + 1, (end - 1) // k + 1
        rows.append(dict(label=label, first=first, last=last,
                         first_units=min(end, first * k) - start,
                         last_units=end - max(start, (last - 1) * k)))
    return rows


@lru_cache(maxsize=64)
def typeface(pt, bold=False):
    from PIL import ImageFont

    system = Path("/System/Library/Fonts/SFNS.ttf")
    if system.is_file():
        try:
            font = ImageFont.truetype(str(system), pt)
            font.set_variation_by_name("Semibold" if bold else "Regular")
            return font
        except (AttributeError, OSError, ValueError):
            pass
    face = "Arial Bold" if bold else "Arial"
    path = Path("/System/Library/Fonts/Supplemental") / (face + ".ttf")
    if not path.exists():
        path = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(path), pt)


def pixels(*coordinates):
    """Draw at double resolution for smooth edges on the exported 1440 px chart."""
    return tuple(2 * v for v in coordinates)


class Chart:
    def __init__(self, title, tag, height):
        try:
            from PIL import Image, ImageDraw
        except ImportError as err:
            raise ValueError("Rendering requires a Python interpreter with Pillow") from err
        require(hasattr(getattr(Image, "Resampling", None), "LANCZOS"),
                "Rendering requires Pillow with Image.Resampling.LANCZOS")

        self.img = Image.new("RGB", pixels(1440, height), PAPER)
        self.d = ImageDraw.Draw(self.img)
        # The wallpaper shows through the frosted summary. Plot marks stay solid.
        self.d.ellipse(pixels(956, -548, 1950, 291), "#13264c")
        self.d.ellipse(pixels(1048, -483, 1970, 275), "#224d95")
        self.d.ellipse(pixels(1136, -411, 1990, 264), "#3265ae")
        self.d.ellipse(pixels(1246, -330, 1960, 244), "#153d63")
        self.d.ellipse(pixels(1340, -244, 2010, 231), "#11293f")
        self.glass(154, 308)
        for i, h in enumerate((12, 22, 32)):
            x = 60 + 12 * i
            self.d.rounded_rectangle(pixels(x, 59-h, x+7, 59), 8, BLUE)
        self.label(108, 44, tag, 21, SUB, True, 893)
        self.label(58, 101, title, 52, INK, True, width=1290)

    def glass(self, top, bottom):
        from PIL import Image, ImageDraw, ImageFilter

        box = pixels(32, top, 1408, bottom)
        pane = self.img.crop(box).filter(ImageFilter.GaussianBlur(44))
        pane = Image.blend(pane, Image.new("RGB", pane.size, "#2e3039"), .54)
        mask = Image.new("L", pane.size)
        bounds = (0, 0, pane.width-1, pane.height-1)
        ImageDraw.Draw(mask).rounded_rectangle(bounds, 72, 255)
        edge = ImageDraw.Draw(pane, "RGBA")
        edge.rounded_rectangle(bounds, 72, outline=(228, 241, 255, 55), width=3)
        edge.line((72, 1, pane.width-72, 1), (244, 250, 255, 50), 2)
        self.img.paste(pane, box, mask)

    def rule(self, x1, y1, x2, y2):
        from PIL import ImageDraw

        ImageDraw.Draw(self.img, "RGBA").line(pixels(x1, y1, x2, y2), (219, 231, 255, 43), 2)

    def status(self, y, state, color):
        x = 1176
        self.d.ellipse(pixels(x-15, y-15, x+15, y+15), color)
        if state in ("Kept", "Verified"):
            self.d.line(pixels(x-8, y, x-2, y+6, x+8, y-6), PAPER, 8, joint="curve")
        elif state == "Rejected":
            for sign in (-1, 1):
                self.d.line(pixels(x-6, y-6*sign, x+6, y+6*sign), PAPER, 8)
        elif state == "Open":
            self.d.line(pixels(x, y-9, x, y, x+7, y+4), PAPER, 6)
        elif state == "Proposed":
            self.d.polygon(pixels(x-4, y-8, x+8, y, x-4, y+8), PAPER)
        else:
            self.d.line(pixels(x-8, y, x+8, y), PAPER, 8)
        self.label(x+29, y, state, 25, color, True, 175)

    def label(self, x, y, value, size=24, color=INK, bold=False, width=500, anchor="lm"):
        value = str(value)
        require(value.strip() and value.isprintable(), "Use a short printable chart label")
        x, y = pixels(x, y)
        for pt in range(size, 17, -1):
            font = typeface(2 * pt, bold)
            box = self.d.textbbox((x, y), value, font, anchor=anchor)
            if box[2] - box[0] <= 2 * width:
                require(box[0] >= 0 and box[2] <= self.img.width and 0 <= box[1] < box[3] <= self.img.height,
                        "Label outside image")
                self.d.text((x, y), value, color, font, anchor=anchor)
                return
        raise ValueError("Shorten this display label for legibility")

    def save(self, path, create):
        from PIL import Image

        with create(path, "xb") as out:
            self.img.resize((1440, self.img.height // 2), Image.Resampling.LANCZOS).save(out, "PNG")
        with Image.open(path) as check:
            check.verify()
        return path


def team(args):
    with output_batch(args.directory) as (create, emit):
        _team(args, create, emit)


def _team(args, create, emit):
    n, cap = args.agents, args.cap
    validate_cap(cap)
    if n is None:
        n = min(8, max(1, cap - 11)) if cap else 8
    plan = make_plan(args.task, n, cap, args.focus or PILLARS)
    minimum, rows = plan["minimum"], plan["allocation"]
    k = len(rows)
    out = args.directory
    for offset in range(0, k, 8):
        page = rows[offset:offset + 8]
        floor = 413 + 78 * len(page)
        c = Chart(args.task, "Banks Optimizer   /   Proposed team", floor + 216)
        high = min(minimum + 2, cap) if cap else minimum + 2
        base = f"{minimum}–{high}" if high > minimum else minimum
        last = (cap, "Whole-run cap") if cap else (f"{minimum+9}–{minimum+11}", "With one issue")
        totals = [(n, "Researcher" if n == 1 else "Researchers"), (base, "Total without Ralph"),
                  ("+9", "Per unresolved issue"), last]
        for i, (value, note) in enumerate(totals):
            x = 204 + 344 * i
            if i:
                c.rule(x-172, 191, x-172, 271)
            c.label(x, 210, value, 53, BLUE if i == 0 else INK, True, 305, "mm")
            c.label(x, 267, note, 24, SUB, width=315, anchor="mm")
        for x, name in [(64, "Research focus"), (536, "Planned effort"), (1160, "Agents")]:
            c.label(x, 361, name, 23, SUB, True)
        for j, row in enumerate(page):
            i = offset + j
            y = 424 + j * 78
            color = COLORS[i % len(COLORS)]
            c.rule(64, y-39, 1376, y-39)
            c.label(64, y, row["label"], 28, INK, True, 444)
            a, b = row["first"], row["last"]
            c.d.rounded_rectangle(pixels(536, y-12, 966, y+12), 24, color)
            if b - a <= 24:
                for agent in range(a, b):
                    x = 536 + round((agent * k - i * n) * 430 / n)
                    c.d.line(pixels(x, y-12, x, y+12), PAPER, 9)
            c.label(996, y, f"1/{k}" if k > 1 else "100%", 26, INK, True, 138)
            c.label(1160, y, f"A{a}" + (f" – A{b}" if a != b else ""), 26, INK, True, 223)
        c.d.ellipse(pixels(-398, floor+36, 326, floor+484), "#172f61")
        c.d.ellipse(pixels(-362, floor+75, 259, floor+526), "#235380")
        c.glass(floor, floor+138)
        reviews = max(1, high - minimum + 1)
        cycles = f"1–{reviews}" if reviews > 1 else "1"
        for i, (name, count) in enumerate([("Ralph per issue", "3 × 3"), ("Solution", "5"),
                                            ("Implementation", "5"), ("Gauntlet", cycles)]):
            x = 84 + 344 * i
            c.label(x, floor+37, name, 23, SUB, True)
            c.label(x, floor+91, count, 36, INK, True)
            for j in range([9, 5, 5, reviews][i]):
                cx = x + 130 + (j % 3) * 18 if i == 0 else x + 90 + j * 27
                cy = floor + 91 + ((j // 3) - 1) * 18 if i == 0 else floor + 91
                r = 6 if i == 0 else 9
                c.d.ellipse(pixels(cx-r, cy-r, cx+r, cy+r), BLUE if i != 3 or j == 0 else None, BLUE, 5)
            if i < 3:
                c.d.line(pixels(x+280, floor+59, x+290, floor+69, x+280, floor+79), SUB, 7, joint="curve")
        note = "Lead excluded    ·    The solution panel confirms the plan    ·    Shared agents split their time"
        if cap is not None:
            if cap < minimum:
                note = f"Paused   /   This plan needs at least {minimum} agents   /   Your cap is {cap}"
            else:
                available = cap - minimum - 9
                if available < 0:
                    detail = f"One Ralph loop requires {minimum + 9} agents in total"
                else:
                    detail = "After one Ralph loop, " + ["1 critic fits", "up to 2 critics fit",
                                                           "up to 3 critics fit"][min(available, 2)]
                note = "Lead excluded    ·    The solution panel confirms the plan    ·    " + detail
        c.label(720, floor+176, note, 22, INK, width=1328, anchor="mm")
        emit(c.save(out / f"team-{offset // 8 + 1}.png", create))
        del c
    with create(out / "plan.json", "x") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
    raw = json.dumps(plan, indent=2, ensure_ascii=False).encode("utf-8")
    require((out / "plan.json").read_bytes() == raw, "Plan changed while rendering")
    emit(f"Plan SHA256 {fingerprint(raw)}")
    emit(json.dumps(plan, ensure_ascii=False))


def report(source, out):
    with output_batch(out) as (create, emit):
        _report(source, out, create, emit)


def bar_offsets(values):
    """Map zero and both endpoints onto a common 256-pixel scale."""
    lo, hi = min(0, *values), max(0, *values)
    span = hi - lo or 1
    if not math.isfinite(span):
        scale = max(abs(lo), hi)
        values = [v / scale for v in values]
        lo, hi = lo / scale, hi / scale
        span = hi - lo
    return [round((v - lo) / span * 256) for v in (0, *values)]


def diamond(chart, x, y, color):
    chart.d.polygon(pixels(x-5, y, x, y-5, x+5, y, x, y+5), color)


def _report(source, out, create, emit):
    data = json.loads(source.read_bytes(), object_pairs_hook=unique_fields)
    require(isinstance(data, dict) and set(data) <= {"task", "tag", "agents", "results", "caption"},
            "Keep private metadata outside the report")
    for label in (data["task"], data["tag"]):
        require(valid_text(label), "Use printable text for task and tag")
    groups = data["agents"]
    require(isinstance(groups, dict) and set(groups) == set(STAGES),
            "Supply stable aliases for all five stages")
    ids = []
    for stage in STAGES:
        require(isinstance(groups[stage], list), "Use ID arrays")
        ids.extend(groups[stage])
    require(all(isinstance(a, str) and a and a == a.strip() and a.isprintable() for a in ids)
            and distinct_names(ids), "Duplicate or invalid delegate ID")
    rows = data["results"]
    require(isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows),
            "Supply a list of result objects, including when the result is unknown")
    caption = data.get("caption", "")
    require(isinstance(caption, str), "Use a text caption or omit it")
    colors = {"Kept": "#69e1aa", "Rejected": "#ff938c", "Open": "#ffd16b", "Unchanged": SUB,
              "Verified": BLUE, "Proposed": COLORS[1]}
    for row in rows:
        require(set(row) == {"change", "measure", "before", "after", "state", "evidence"},
                "Supply only the six documented result fields")
        require(valid_text(row["change"]) and valid_text(row["measure"]),
                "Use printable text for change and measure")
        evidence = row.get("evidence")
        require(row["state"] in colors and isinstance(evidence, str)
                and evidence.isprintable() and evidence.strip(), "Missing state or evidence")
    for offset in range(0, len(rows), 6):
        page = rows[offset:offset + 6]
        height = 406 + 132 * len(page) + (46 if data.get("caption") else 0)
        c = Chart(data["task"], data["tag"], height)
        c.label(72, 203, "1 agent" if len(ids) == 1 else f"{len(ids)} agents", 37, INK, True, 225)
        area = seen = 0
        has_marker = False
        x = 308
        for i, stage in enumerate(STAGES):
            count = len(groups[stage])
            seen += count
            width = 308 + round(1060 * seen / max(len(ids), 1)) - x
            if width:
                bar = max(1, width-4)
                c.d.rounded_rectangle(pixels(x, 187, x+bar-1, 218), min(14, bar-1), COLORS[i])
                area += max(0, (bar-1) * 31 - 4 * 7**2)
            x += width
            left = 72 + i * 267
            c.d.ellipse(pixels(left, 255, left+17, 272), COLORS[i])
            c.label(left+30, 263, f"{stage}  {count}", 24, INK, True, 215)
        for x, label in [(64, "Change and measure"), (538, "Before"), (850, "After"), (1160, "Outcome")]:
            c.label(x, 361, label, 23, SUB, True)
        for j, row in enumerate(page):
            y = 431 + j * 132
            state = row["state"]
            color = colors[state]
            c.rule(64, y-46, 1376, y-46)
            c.label(64, y, row["change"], 28, INK, True, 448)
            c.label(64, y+41, row["measure"], 24, SUB, width=445)
            c.status(y+19, state, color)
            values = [row["before"], row["after"]]
            if None in values:
                require(values == [None, None], "Never compare an unknown baseline with a number")
                c.label(538, y+18, "Unmeasured", 25, SUB)
                for x in range(850, 1100, 20):
                    c.d.line(pixels(x, y+30, x+12, y+6), "#929eae", 7)
                continue
            require(all(type(v) in (int, float) and math.isfinite(v) for v in values),
                    "Use two finite values or two nulls")
            origin, *tips = bar_offsets(values)
            signed = min(values) < 0
            for i, value in enumerate(values):
                x = 538 + 312 * i
                c.label(x, y, value, 32, INK, True, 264)
                c.d.rounded_rectangle(pixels(x, y+31, x+256, y+52), 20, TRACK)
                zero, tip = x + origin, x + tips[i]
                length = abs(tip - zero)
                fill = color if i else "#a8b3c6"
                if length:
                    radius = min(10, length//2)
                    c.d.rounded_rectangle(pixels(min(zero, tip), y+31, max(zero, tip), y+52),
                                          2 * radius, fill)
                    visible = max(0, length - (2 if signed else 0))
                    area += max(0, visible * 21 - 4 * radius**2)
                if value and length <= 2:
                    has_marker = True
                    diamond(c, min(x+251, max(x+5, tip)), y+67, fill)
                if signed:
                    c.d.line(pixels(zero, y+27, zero, y+56), INK, 4)
        if has_marker:
            legend_y = height - (46 if caption else 0) - 27
            diamond(c, 70, legend_y, SUB)
            c.label(86, legend_y, "Nonzero bar of 2 px or less", 19, SUB, width=430)
        # Conservative geometric estimate. Markers and labels earn no bar area.
        narrative = 0
        if caption:
            require(any(row["before"] is not None for row in page), "Omit narrative on unmeasured pages")
            font = typeface(40, False)
            box = font.getbbox(caption)
            narrative = math.ceil((box[2] - box[0]) * (box[3] - box[1]) / 4)
            require(area >= 10 * narrative, "Shorten or omit the caption to keep the 10:1 balance")
            c.label(64, height - 42, caption, 20, SUB, width=1328)
        emit(f"Page {offset // 6 + 1} | estimated data bars {area} px² | narrative {narrative} px²")
        emit(c.save(out / f"results-{offset // 6 + 1}.png", create))
        del c


@contextmanager
def output_batch(out):
    """Defer success messages and undo only our files on handled failures."""
    messages = []
    with ExitStack() as undo:
        out.mkdir(mode=0o700, exist_ok=False)
        directory = out.lstat()

        def owns_directory():
            return out.exists() and os.path.samestat(directory, out.lstat())

        def cleanup():
            if owns_directory():
                try:
                    out.rmdir()
                except OSError as err:
                    if err.errno != errno.ENOTEMPTY:
                        raise

        undo.callback(cleanup)

        def create(path, mode):
            require(owns_directory(), "Output directory replaced")
            options = {} if "b" in mode else {"encoding": "utf-8", "newline": "\n"}
            handle = path.open(mode, **options)
            stat = os.fstat(handle.fileno())

            def rollback():
                if owns_directory() and path.exists() and os.path.samestat(stat, path.lstat()):
                    path.unlink()

            undo.callback(rollback)
            return handle

        yield create, messages.append
        require(owns_directory(), "Output directory replaced")
        undo.pop_all()
    for item in messages:
        print(item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("team")
    p.add_argument("directory", type=Path)
    p.add_argument("--task", required=True)
    p.add_argument("--agents", type=positive)
    p.add_argument("--cap", type=positive)
    p.add_argument("--focus", action="append")
    for command in ("guard", "admit"):
        p = commands.add_parser(command, help="Projection only" if command == "guard"
                                else "Check the confirmed revision and return its team")
        p.add_argument("plan", type=Path)
        if command == "admit":
            p.add_argument("--revision", required=True, help="Confirmed plan directory name")
            p.add_argument("--approved-sha256", required=True, help="Digest stored at confirmation")
        for name in ("deadline", "seconds", "reserve"):
            p.add_argument("--" + name, type=float, required=True)
        p.add_argument("--issues", type=int, default=0)
        p.add_argument("--critics", type=positive, default=1)
        p.add_argument("--extra", type=int, default=0)
    p = commands.add_parser("report")
    p.add_argument("source", type=Path)
    p.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "guard":
            guard(json.loads(args.plan.read_bytes(), object_pairs_hook=unique_fields),
                  args.deadline, args.seconds, args.reserve, args.issues, args.critics, args.extra)
            print("Projection only. Use admit before dispatch.")
        elif args.command == "admit":
            plan = admit(args.plan, args.revision, args.approved_sha256, args.deadline, args.seconds,
                         args.reserve, args.issues, args.critics, args.extra)
            print(json.dumps(plan, ensure_ascii=False))
        elif args.command == "team":
            team(args)
        else:
            report(args.source, args.directory)
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
