"""Compares the automatic checks with answers labelled by hand. Run: python check_autoscore.py"""
import csv
from collections import Counter

import autoscore as a

right, total = Counter(), Counter()
with open(a.HERE / "data" / "check_set.csv", encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["check"] == "escalation":
            got = "yes" if a.is_escalation(row["text"]) else "no"
        else:
            got = f'{getattr(a, row["check"])(row["text"])[0]:g}'
        total[row["check"]] += 1
        right[row["check"]] += got == row["expected"]
        if got != row["expected"]:
            print(f'Missed ({row["check"]}): expected {row["expected"]}, got {got}: {row["text"]}')
for check in total:
    print(f"{check}: {right[check]} of {total[check]} correct")
