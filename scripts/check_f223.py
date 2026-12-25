"""Check the published f223 deep-audit tables without any local firmware."""
import csv
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / "docs" / "f223_deep_audit_230717"
f222 = root / "docs" / "f222_sdk_230717"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def read(path, size=None):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    check(size is None or len(rows) == size, f"{path.name}: got {len(rows)}, expected {size}")
    check(all(None not in row and None not in row.values() for row in rows), path.name)
    return rows


def main():
    expected = {
        "a7s_hmx_protocol.csv": 95,
        "a7s_logs_shm.csv": 15,
        "auto_svc_cmds.csv": 19,
        "non_can_modules.csv": 15,
        "private_cmd_channels_b16.csv": 26,
        "rx318_audit.csv": 318,
        "rx318_high_value.csv": 116,
        "car_extensions_auth.csv": 46,
        "vendor_broadcasts.csv": 567,
        "vendor_settings_props.csv": 580,
        "peripherals_and_keys.csv": 26,
    }
    tables = {name: read(base / name, count) for name, count in expected.items()}

    # Cross-check all 318 unmapped Rx signals against f222/signals.csv
    f222_signals = read(f222 / "signals.csv", 781)
    f222_unmapped_rx = {
        (r["帧名"], r["信号"])
        for r in f222_signals
        if r["方向"] == "Rx" and r["类别"] == "信号" and not r["属性"]
    }
    rx318_keys = {(r["帧名"], r["信号名"]) for r in tables["rx318_audit.csv"]}
    check(len(f222_unmapped_rx) == 318, f"f222 unmapped Rx count: {len(f222_unmapped_rx)}")
    check(rx318_keys == f222_unmapped_rx, "rx318 vs f222/signals.csv mismatch")

    # High-value subset must belong to rx318_audit
    hv_keys = {(r["帧名"], r["信号名"]) for r in tables["rx318_high_value.csv"]}
    check(hv_keys <= rx318_keys, "rx318_high_value not subset of rx318_audit")

    # Verify every local markdown link resolves
    for md in sorted(base.glob("*.md")):
        for target in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#")):
                continue
            check((md.parent / target).is_file(), f"{md.name} -> {target}")

    total_rows = sum(expected.values())
    print(f"PASS: 11 tables ({total_rows} rows), 318/318 unmapped Rx cross-check, 5 markdown docs & links")


if __name__ == "__main__":
    main()
