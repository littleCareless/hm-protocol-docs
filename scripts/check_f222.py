"""Check the published 230717 research tables without any local firmware."""
import csv
import re
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "docs" / "f222_sdk_230717"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def read(name, size=None):
    with (base / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    check(size is None or len(rows) == size, name)
    check(all(None not in row and None not in row.values() for row in rows), name)
    return rows


def main():
    signals = read("signals", 781)
    check(sum(bool(r["属性"]) for r in signals) == 273, "mapped")
    rx = [r for r in signals if r["方向"] == "Rx" and r["属性"]]
    regular = [r for r in rx if r["类别"] == "信号"]
    check(len(regular) == 141 and len({r["属性"] for r in regular}) == 122, "Rx signals")
    check(len({r["属性"] for r in rx}) == 123, "Rx total")
    old = read("../f219_cluster_transport/dl3c-signals", 39)
    keys = {((r["属性"] or "0x0").lower(), r["信号"], r["帧名"]) for r in signals}
    for row in old:
        check((row["property_id"].lower(), row["signal_name"], row["frame_name"]) in keys, row)
    reader = read("reader", 135)
    ids = {r["ID"] for r in reader}
    check(len(ids) == 135 and all(r["属性"] in ids for r in rx), "reader keys")
    check(Counter(r["SDK模式"] for r in reader) == dict(LIVE=5, READ=115, METADATA=15), "modes")
    for version, expected in [("v010声明", 111), ("v011声明", 116)]:
        check(sum(r[version] == "1" and r["SDK模式"] != "METADATA" and
                  r["保护级别"] in {"normal", "dangerous"} for r in reader) == expected, version)
    cb = read("callbacks")
    check({r["属性"] for r in cb} <= ids, "callback keys")
    for col, total, num_ids, packages in [("回调常量处数", 121, 51, 25), ("注册配对候选数", 33, 10, 13)]:
        active = [r for r in cb if int(r[col])]
        check(sum(int(r[col]) for r in active) == total, col)
        check(len({r["属性"] for r in active}) == num_ids and len({r["包"] for r in active}) == packages, col)
        for prop in reader:
            check(sum(int(r[col]) for r in active if r["属性"] == prop["ID"]) == int(prop[col]), prop["ID"])
    for name, count in [("broadcast", 3822), ("jni", 2864), ("jni-review", 140)]:
        check(sum(int(r["记录数"]) for r in read(name)) == count, name)
    for name, count in [("matrix", 533), ("tp", 37), ("tp-uses", 33), ("components", 7), ("hal", 37), ("audio", 26)]:
        read(name, count)
    survey = (base / "survey.md").read_text(encoding="utf-8")
    for prefix, n in [("", 29), ("U", 20)]:
        nums = re.findall(r"^\| " + prefix + r"(\d+) \|", survey, re.M)
        check(list(map(int, nums)) == list(range(1, n + 1)), prefix or "survey")
    for md in base.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
            check((md.parent / target).is_file(), target)
    print("PASS: 12 tables, 39 reference rows, 29 topics, 20 unresolved questions, local links")


if __name__ == "__main__":
    main()
