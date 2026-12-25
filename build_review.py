"""Scores the tickets automatically and writes the review page.

python build_review.py                  -> made-up tickets in data/tickets.json
python build_review.py my_tickets.json  -> tickets downloaded with fetch_zendesk.py
"""
import json
import sys
from pathlib import Path

import autoscore

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    own = len(sys.argv) > 1
    tickets = load(sys.argv[1] if own else HERE / "data" / "tickets.json")
    for t in tickets:
        t["auto"] = autoscore.score_ticket(t)
    data = {"demo": not own, "scorecard": load(HERE / "data" / "scorecard.json"),
            "settings": load(HERE / "data" / "settings.json"), "tickets": tickets}
    text = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    page = (HERE / "template.html").read_text(encoding="utf-8").replace("/*DATA*/null", text)
    (HERE / "quality-review.html").write_text(page, encoding="utf-8")
    print(f"{len(tickets)} tickets scored for tone, grammar and escalation handling.")
    print("Open quality-review.html to finish the review.")


if __name__ == "__main__":
    main()
