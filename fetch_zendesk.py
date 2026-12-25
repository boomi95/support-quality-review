"""Downloads a random pool of one month's solved tickets per agent from Zendesk.

The review page then picks the weekly tickets for each category from this pool.

It only reads from Zendesk. Copy config.example.json to config.json, fill it in, set
the ZENDESK_TOKEN environment variable to an OAuth access token, then run:

python fetch_zendesk.py  ->  my_tickets.json
"""
import json
import os
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent


def get(url, token):
    for attempt in range(4):
        try:
            request = Request(url, headers={"Authorization": f"Bearer {token}"})
            with urlopen(request, timeout=30) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After", 30)))


def pages(url, token, base):
    """Follow cursor pagination until there is nothing left."""
    while url:
        page = get(url, token)
        yield page
        url = page["links"]["next"] if page.get("meta", {}).get("has_more") else None
        if url and not url.startswith(base + "/"):
            raise ValueError("Zendesk returned a link to another site")


def solved_tickets(base, month, token):
    year, number = map(int, month.split("-"))
    after = f"{year + number // 12}-{number % 12 + 1:02}-01"
    query = {"query": f"solved>={month}-01 solved<{after}", "filter[type]": "ticket", "page[size]": 100}
    url = f"{base}/api/v2/search/export?{urlencode(query)}"
    return [t for page in pages(url, token, base) for t in page["results"]]


def sample(tickets, size, seed):
    """The same number of random tickets for every agent. The seed makes the draw repeatable."""
    rng, by_agent = random.Random(seed), {}
    for t in tickets:
        if t.get("assignee_id"):
            by_agent.setdefault(t["assignee_id"], []).append(t)
    return [t for a in sorted(by_agent) for t in rng.sample(sorted(by_agent[a], key=lambda t: t["id"]),
                                                             min(size, len(by_agent[a])))]


def hours(start, end):
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((parse(end) - parse(start)).total_seconds() / 3600)


def convert(t, names, groups, config, base, token):
    comments, files = [], 0
    url = f"{base}/api/v2/tickets/{t['id']}/comments?{urlencode({'page[size]': 100})}"
    for page in pages(url, token, base):
        for c in page["comments"]:
            if c["public"]:
                files += len(c.get("attachments", []))
                comments.append({"from": "customer" if c["author_id"] == t["requester_id"] else "agent",
                                 "hour": hours(t["created_at"], c["created_at"]), "text": c.get("plain_body") or c["body"]})
    # Solved in this month according to the search, so keep the date inside it.
    solved = get(f"{base}/api/v2/tickets/{t['id']}/metrics", token)["ticket_metric"]["solved_at"] or ""
    solved = solved[:10] if solved.startswith(config["month"]) else config["month"] + "-01"
    values = {f["id"]: f["value"] for f in t.get("custom_fields", [])}
    fields = {name: str(values.get(i) or "") for name, i in config["fields"].items()}
    fields["Priority"] = t.get("priority") or ""
    return {"id": t["id"], "team": groups.get(t.get("group_id"), "No team"), "agent": names[t["assignee_id"]],
            "subject": t["subject"], "solved": solved, "attachments": files, "fields": fields,
            "comments": comments, "url": f"{base}/agent/tickets/{t['id']}"}


def download(config, token, base):
    picked = sample(solved_tickets(base, config["month"], token), config["tickets_per_agent"], config["month"])
    names, groups = {}, {}
    for t in picked:
        if t["assignee_id"] not in names:
            names[t["assignee_id"]] = get(f"{base}/api/v2/users/{t['assignee_id']}", token)["user"]["name"]
        if t.get("group_id") and t["group_id"] not in groups:
            groups[t["group_id"]] = get(f"{base}/api/v2/groups/{t['group_id']}", token)["group"]["name"]
    return [convert(t, names, groups, config, base, token) for t in picked]


def main():
    path, token = HERE / "config.json", os.environ.get("ZENDESK_TOKEN")
    if not path.exists() or not token:
        sys.exit("Create config.json from config.example.json and set ZENDESK_TOKEN first.")
    config = json.loads(path.read_text(encoding="utf-8"))
    if not re.fullmatch(r"[a-z0-9-]+", config["subdomain"]):
        sys.exit("The subdomain should be only the first part of your Zendesk address.")
    tickets = download(config, token, f"https://{config['subdomain']}.zendesk.com")
    (HERE / "my_tickets.json").write_text(json.dumps(tickets, indent=1), encoding="utf-8")
    print(f"{len(tickets)} tickets saved. Next: python build_review.py my_tickets.json")


if __name__ == "__main__":
    main()
