"""Run: python -m unittest"""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import autoscore as a
import fetch_zendesk as z


def talk(*turns):
    return [{"from": who, "hour": i, "text": text} for i, (who, text) in enumerate(turns)]


class AutoScore(unittest.TestCase):
    def test_tone(self):
        self.assertEqual(a.tone("Thank you, the bill is loaded.")[0], 1)
        self.assertEqual(a.tone("Bill loaded.")[0], 0.5)
        self.assertEqual(a.tone("Thank you, but you should have checked.")[0], 0)

    def test_grammar(self):
        self.assertEqual(a.grammar("The kWh value on the meter is correct.")[0], 1)
        self.assertEqual(a.grammar("The file is is ready.")[0], 0.5)
        self.assertEqual(a.grammar("hi, i recieved teh file.")[0], 0)

    def test_escalation(self):
        self.assertIsNone(a.escalation(talk(("customer", "Please check the May bill.")))[0])
        angry = ("customer", "This is unacceptable.")
        self.assertEqual(a.escalation(talk(angry, ("agent", "I apologise. I will fix this today.")))[0], 1)
        self.assertEqual(a.escalation(talk(angry, ("agent", "Check next week.")))[0], 0)
        self.assertEqual(a.escalation(talk(angry))[0], 0)

    def test_marks_show_the_exact_words(self):
        comments = talk(("customer", "Hi 🙂 This is unacceptable."), ("agent", "i will fix teh bill. Sorry for the wait."))
        words = [[c["text"][s:e] for s, e, _, _ in m] for c, m in zip(comments, a.marks(comments))]
        self.assertEqual(words, [["unacceptable"], ["i", "teh", "Sorry"]])
        blunt = talk(("agent", "Thank you, but you should have checked."))
        self.assertEqual([m[2:] for m in a.marks(blunt)[0]], [["bad", "Tone: blunt wording"]])

    def test_sentiment(self):
        good = a.score_ticket({"comments": talk(("customer", "Great support, thank you!"))})
        bad = a.score_ticket({"comments": talk(("customer", "This is terrible and frustrating."))})
        self.assertEqual((good["sentiment"], bad["sentiment"]), ("Positive", "Negative"))


class Scorecard(unittest.TestCase):
    def test_weights_add_up_to_100(self):
        card = json.loads((a.HERE / "data" / "scorecard.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(c["weight"] for c in card), 100)


class FakeZendesk(BaseHTTPRequestHandler):
    def do_GET(self):
        url, base = urlparse(self.path), f"http://127.0.0.1:{self.server.server_port}"
        ticket = lambda i, who: {"id": i, "assignee_id": who, "group_id": 9, "requester_id": 1, "subject": f"Ticket {i}",
                                 "created_at": "2026-12-01T00:00:00Z", "priority": None,
                                 "custom_fields": [{"id": 5, "value": "Tariff"}]}
        done = {"meta": {"has_more": False}, "links": {"next": None}}
        if url.path.endswith("/search/export"):
            query = parse_qs(url.query)
            self.server.queries.append(query)
            if "page[after]" in query:
                body = {"results": [ticket(i, 8) for i in range(20, 22)], **done}
            else:
                body = {"results": [ticket(i, 7) for i in range(1, 11)], "meta": {"has_more": True},
                        "links": {"next": f"{base}/api/v2/search/export?page%5Bafter%5D=x"}}
        elif url.path.endswith("/comments"):
            comment = lambda who, public, text: {"author_id": who, "public": public, "body": text, "plain_body": text,
                                                 "created_at": "2026-12-01T05:00:00Z", "attachments": []}
            body = {"comments": [comment(1, True, "Hello"), comment(7, False, "Internal"), comment(7, True, "Reply")], **done}
        elif url.path.endswith("/metrics"):
            body = {"ticket_metric": {"solved_at": "2026-12-09T10:00:00Z"}}
        elif "/users/" in url.path:
            body = {"user": {"name": "Agent " + url.path.split("/")[-1]}}
        else:
            body = {"group": {"name": "Tariff"}}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def log_message(self, *args):
        pass


class Download(unittest.TestCase):
    def test_sample_and_convert(self):
        server = HTTPServer(("127.0.0.1", 0), FakeZendesk)
        server.queries = []
        threading.Thread(target=server.serve_forever, daemon=True).start()
        config = {"month": "2026-12", "tickets_per_agent": 3, "fields": {"Product": 5, "Disposition": 6}}
        base = f"http://127.0.0.1:{server.server_port}"
        first, second = z.download(config, "x", base), z.download(config, "x", base)
        server.shutdown()
        server.server_close()
        self.assertEqual(first, second)  # the draw is repeatable
        self.assertEqual([t["agent"] for t in first], ["Agent 7"] * 3 + ["Agent 8"] * 2)
        self.assertEqual(server.queries[0]["query"], ["solved>=2026-12-01 solved<2027-01-01"])
        self.assertEqual(first[0]["fields"], {"Product": "Tariff", "Disposition": "", "Priority": ""})
        self.assertEqual([c["text"] for c in first[0]["comments"]], ["Hello", "Reply"])  # internal notes are left out
        self.assertEqual(first[0]["comments"][1]["hour"], 5)
        self.assertEqual(first[0]["solved"], "2026-12-09")


if __name__ == "__main__":
    unittest.main()
