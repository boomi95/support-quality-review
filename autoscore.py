"""Automatic checks for tone, grammar and escalation handling.

Two open-source packages do the general work (VADER for sentiment, pyspellchecker
for spelling). data/phrases.csv adds the wording that matters to a support team.
Every check returns a score of 0, 0.5 or 1 and the reason for it.
"""
import csv
import re
from pathlib import Path

from spellchecker import SpellChecker
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

HERE = Path(__file__).resolve().parent
VERY_NEGATIVE = -0.6

PHRASES = {}
with open(HERE / "data" / "phrases.csv", encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        PHRASES.setdefault(row["type"], []).append(row["phrase"])

_sentiment = SentimentIntensityAnalyzer()
_spelling = SpellChecker()
_spelling.word_frequency.load_words(PHRASES["known_word"])


def found(kind, text):
    text = text.lower().replace("’", "'")
    return [p for p in PHRASES[kind] if re.search(rf"\b{re.escape(p)}", text)]


def sentiment(text):
    return _sentiment.polarity_scores(text)["compound"]


def tone(agent_text):
    blunt = found("blunt", agent_text)
    if blunt:
        return 0, f'Blunt wording: "{blunt[0]}"'
    if found("courteous", agent_text) or found("ownership", agent_text):
        return 1, "Polite wording found"
    return 0.5, "No courteous wording found"


def grammar(agent_text):
    problems = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", agent_text.strip()):
        if sentence and sentence[0].islower():
            problems.append(f'"{sentence.split()[0].strip(',.')}" needs a capital letter')
    problems += [f'"{w}" is repeated' for w in re.findall(r"\b(\w+) \1\b", agent_text, re.I)]
    if re.search(r"\bi\b", agent_text):
        problems.append('"i" needs a capital letter')
    # Skip names, codes and numbers: only check words written in lower case.
    words = re.findall(r"(?<![\w'@./-])[a-z]{3,}(?![\w'@/-])", agent_text)
    problems += [f'Spelling: "{w}"' for w in sorted(_spelling.unknown(words))]
    score = 1 if not problems else 0.5 if len(problems) <= 2 else 0
    return score, "; ".join(problems[:4]) or "No problems found"


def is_escalation(customer_text):
    hits = found("escalation", customer_text)
    if hits:
        return f'"{hits[0]}"'
    return "very negative message" if sentiment(customer_text) <= VERY_NEGATIVE else None


def escalation(comments):
    """Did the agent take ownership in the first reply after an escalation?"""
    for i, c in enumerate(comments):
        if c["from"] != "customer":
            continue
        reason = is_escalation(c["text"])
        if reason:
            reply = next((x["text"] for x in comments[i + 1:] if x["from"] == "agent"), "")
            if not reply:
                return 0, f"Customer escalated ({reason}) and got no reply"
            if found("ownership", reply):
                return 1, f"Customer escalated ({reason}). Agent took ownership"
            return 0, f"Customer escalated ({reason}). No ownership in the reply"
    return None, "No escalation, so this is not counted"


def score_ticket(ticket):
    agent_text = "\n".join(c["text"] for c in ticket["comments"] if c["from"] == "agent")
    customer_text = "\n".join(c["text"] for c in ticket["comments"] if c["from"] == "customer")
    result = {}
    for name, (score, reason) in {"tone": tone(agent_text), "grammar": grammar(agent_text),
                                  "escalation": escalation(ticket["comments"])}.items():
        result[name] = {"score": score, "reason": reason}
    mood = sentiment(customer_text)
    result["sentiment"] = "Positive" if mood >= 0.05 else "Negative" if mood <= -0.05 else "Neutral"
    result["appreciation"] = bool(found("appreciation", customer_text))
    return result
