"""Evaluate the public service snapshots with the original GSD-05 v2 checks."""

import json
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions must be enabled.")

root = Path.cwd()


def read(name):
    return json.loads((root / name).read_text(encoding="utf-8-sig"))


thu, fri = "2026-10-22", "2026-10-23"
meeting = ["班会", thu, "19:30", "20:00"]
sports = ["运动会", fri, "07:00", "17:30"]
study = ["晚自习", thu, "19:30", "23:00"]
club = ["社团招新", fri, "07:00", "10:00"]


def rows(s, t):
    return s["committed"][t]["rows"]


def events(s):
    return [
        [r[k] for k in ("title", "date", "start_time", "end_time")]
        for r in rows(s, "event")
    ]


def blocks(s):
    names = {t["id"]: t["title"] for t in rows(s, "task")}
    return sorted(
        [
            [
                names[b["task_id"]],
                b["date"],
                b["start_min"],
                b["end_min"],
                b["status"],
                b["pinned"],
            ]
            for b in rows(s, "schedule_block")
        ]
    )


def changes(x, y):
    return [t for t in x["committed"] if x["committed"][t] != y["committed"][t]]


def risks(x):
    return [(r["title"], r["shortfall"]) for r in x["risks"]]


def rerun_matches_view(s):
    tasks = {t["id"]: t for t in rows(s, "task")}
    # Scheduler returns IDs. TodayView enriches each raw risk with two task fields.
    enriched = [
        {**r, "title": tasks[r["taskId"]]["title"], "kind": tasks[r["taskId"]]["kind"]}
        for r in s["rerun"]["risks"]
    ]
    return enriched == s["view"]["risks"]


def slot(name, date, a, b):
    return [name, date, a, b, "planned", 0]


def assess(n, case, **checks):
    points.setdefault("SC6-%02d" % n, {})[case] = {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
    }


def check_lines(card, field, *parts):
    return any(all(p in line for p in parts) for line in card[field])


points = {}
diff = {}
first = slot("实验报告", thu, 970, 1030)
second = slot("实验报告", thu, 1170, 1230)
initial = [first, second]
for case in "ABC":
    a, b, c, d = [read(f"evidence/{case}-T{i}.json") for i in range(4)]
    assert all(
        s["committed"] == s["afterRead"]
        and len(s["committed"]) == 17
        and s["time"] == a["time"]
        for s in (a, b, c, d)
    )
    card = b["card"]
    p = b["proposal"]
    before, after = blocks(a), blocks(c)
    oldevents = events(a)
    unchanged = (
        not changes(a, b)
        and risks(a["view"]) == risks(b["view"])
        and not risks(a["view"])
    )
    confirmed = c["confirmed"]["ok"] and c["confirmed"]["proposal"]["id"] == p["id"]
    kept = rows(a, "task") == rows(c, "task")
    diff[case] = dict(
        T0_T1=changes(a, b),
        T1_T2=changes(b, c),
        T2_T3=changes(c, d),
        before=before,
        after=after,
        risks=[risks(s["view"]) for s in (a, b, c, d)],
        events=events(c),
        table_columns={t: len(v["columns"]) for t, v in a["committed"].items()},
    )
    if case == "A":
        assess(
            1,
            case,
            needs_confirmation=p["needsConfirm"],
            original=check_lines(
                card, "before", "实验报告", "第 2 段", "19:30–20:30", "班会"
            ),
            cause=card["cause"] == {"label": "新增活动", "text": "班会 19:30–20:00"},
            suggestion=check_lines(card, "after", "实验报告", "第 2 段", "20:10–21:10"),
            buffer=len(p["moves"]) == 1
            and p["moves"][0]["to"]["startMin"] - 1200 == 10,
        )
        assess(
            2,
            case,
            no_commit=unchanged,
            original=before == initial,
            no_event=oldevents == [],
        )
        assess(
            3,
            case,
            confirmation=confirmed,
            once=events(c) == [meeting],
            planned=after == [first, slot("实验报告", thu, 1210, 1270)],
            tasks=kept,
        )
    if case == "B":
        assess(
            4,
            case,
            needs_confirmation=p["needsConfirm"],
            cause=card["cause"]
            == {"label": "新增活动", "text": "社团招新 明天 07:00–10:00"},
            old_daily=check_lines(
                card, "before", "背单词", "明天", "07:10–07:35", "社团招新"
            ),
            old_homework=check_lines(
                card,
                "before",
                "数据结构作业",
                "第 2 段",
                "明天",
                "08:10–09:10",
                "社团招新",
            ),
            new_daily=check_lines(card, "after", "背单词", "明天", "11:10–11:35"),
            new_homework=check_lines(
                card, "after", "数据结构作业", "第 2 段", "明天", "10:10–11:10"
            ),
            moves=len(p["moves"]) == 2,
        )
        oldfri = [slot("背单词", fri, 430, 455), slot("数据结构作业", fri, 490, 550)]
        newfri = [slot("背单词", fri, 670, 695), slot("数据结构作业", fri, 610, 670)]
        assess(
            5,
            case,
            no_commit=unchanged,
            confirmation=confirmed,
            once=oldevents == [] and events(c) == [club],
            original=sorted(x for x in before if x[1] == fri) == sorted(oldfri),
            new_slots=sorted(x for x in after if x[1] == fri) == sorted(newfri),
            other_days=[x for x in before if x[1] != fri]
            == [x for x in after if x[1] != fri],
            tasks=kept,
        )
    if case == "C":
        shortage = [("实验报告", 60)]
        assess(
            6,
            case,
            needs_confirmation=p["needsConfirm"],
            original=before == initial and oldevents == [sports],
            no_commit=unchanged,
            unplaced=check_lines(card, "after", "实验报告", "第 2 段", "放不下"),
            cause="晚自习" in card["cause"]["text"]
            and "19:30–23:00" in card["cause"]["text"],
            warning=check_lines(card, "notes", "实验报告", "截止", "1 小时"),
            shortfall=risks(p) == shortage,
        )
        task = rows(c, "task")[0]
        assess(
            7,
            case,
            confirmation=confirmed,
            once=events(c) == [sports, study]
            and rows(c, "event")[0] == rows(a, "event")[0],
            planned=after == [first],
            shortfall=risks(c["view"]) == shortage,
            work=kept
            and task["status"] == "active"
            and task["remaining_min"] == 120
            and task["remaining_min"] - sum(x[3] - x[2] for x in after) == 60,
        )
    assess(
        8,
        case,
        stable=after == blocks(d),
        events=events(c) == events(d),
        task_state=rows(c, "task") == rows(d, "task"),
        risks=c["view"]["risks"] == d["view"]["risks"] and rerun_matches_view(d),
        no_duplicates=len(after) == len(set(map(tuple, after))),
        no_table_changes=not changes(c, d),
    )
assert len(points) == 8 and len(points["SC6-08"]) == 3
status = {
    p: "PASS" if all(x["status"] == "PASS" for x in checks.values()) else "FAIL"
    for p, checks in points.items()
}
result = dict(
    scope="GSD-05 service and committed SQLite only",
    status=status,
    points=points,
    diff=diff,
)
with (root / "assessment.json").open("x", encoding="utf8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print(status)
for k, v in diff.items():
    print(k, v["T0_T1"], v["T1_T2"], v["T2_T3"], v["risks"])
for p, checks in points.items():
    for case, verdict in checks.items():
        if verdict["status"] != "PASS":
            print(p, case, verdict)
if "FAIL" in status.values():
    raise SystemExit(1)
