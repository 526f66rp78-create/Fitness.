#!/usr/bin/env python3
"""عرض وتحليل بسيط لبيانات الدايت والتمارين.

الاستخدام:
    python analyze.py            # الدايت + التمارين
    python analyze.py diet       # الدايت بس
    python analyze.py workouts   # التمارين بس
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = [("kcal", "سعرات"), ("protein", "بروتين (جم)"), ("carbs", "كارب (جم)"), ("fat", "دهون (جم)")]


def load(name):
    with open(ROOT / name, encoding="utf-8") as f:
        return json.load(f)


def totals(items):
    """يرجّع (المجاميع، قائمة العناصر اللي ملهاش قيم)."""
    out = {key: 0.0 for key, _ in FIELDS}
    missing = []
    for item in items:
        if any(item.get(key) is None for key, _ in FIELDS):
            missing.append(item["label"])
            continue
        for key, _ in FIELDS:
            out[key] += item[key]
    return out, missing


def fmt(t):
    return " | ".join(f"{name}: {round(t[key])}" for key, name in FIELDS)


def show_diet():
    diet = load("diet.json")
    print(f"=== {diet['plan_name']} ===\n")
    all_items = []
    for meal in diet["meals"]:
        print(meal["name"])
        for item in meal["items"]:
            print(f"  - {item['label']}")
        t, missing = totals(meal["items"])
        suffix = f"  (بدون: {'، '.join(missing)})" if missing else ""
        print(f"  ≈ {fmt(t)}{suffix}\n")
        all_items += meal["items"]

    t, missing = totals(all_items)
    print("إجمالي اليوم (تقريبي)")
    print(f"  ≈ {fmt(t)}")
    if missing:
        print(f"  * غير محسوب: {'، '.join(missing)}")
    print("\nافتراضات:")
    for a in diet["assumptions"]:
        print(f"  * {a}")


def show_workouts():
    data = load("workouts.json")
    for day in data["days"]:
        focus = f" — {day['focus']}" if day.get("focus") else ""
        print(f"\n=== {day['name']}{focus} ===")
        for i, ex in enumerate(day["exercises"], 1):
            weight = f" | الوزن: {ex['weight']}" if ex.get("weight") else ""
            print(f"{i}. {ex['name']}")
            print(f"   المجموعات: {ex['sets']} | التكرارات: {ex['reps']}{weight}")
            if ex.get("notes"):
                print(f"   ملاحظة: {ex['notes']}")


def main():
    parser = argparse.ArgumentParser(description="عرض بيانات الدايت والتمارين")
    parser.add_argument("what", nargs="?", default="all", choices=["all", "diet", "workouts"])
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.what in ("all", "diet"):
        show_diet()
    if args.what in ("all", "workouts"):
        show_workouts()


if __name__ == "__main__":
    main()
