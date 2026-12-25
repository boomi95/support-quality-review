"""Automatic checks for tone, grammar and escalation handling.

Two open-source packages do the general work (VADER for sentiment, pyspellchecker
for spelling). data/phrases.csv adds the wording that matters to a support team.
Every check returns a score of 0, 0.5 or 1 and the reason for it, and marks()
returns the exact words behind it so that the review page can highlight them.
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


def places(kind, text):
    """Every phrase of this kind in the text, as (phrase, start, end)."""
    text = text.replace("’", "'")
    return [(p, *m.span()) for p in PHRASES[kind] for m in re.finditer(rf"\b{re.escape(p)}", text, re.I)]


def found(kind, text):
    return [p for p, _, _ in places(kind, text)]


def sentiment(text):
    return _sentiment.polarity_scores(text)["compound"]


def tone(agent_text):
    blunt = found("blunt", agent_text)
    if blunt:
        return 0, f'Blunt wording: "{blunt[0]}"'
    if found("courteous", agent_text) or found("ownership", agent_text):
        return 1, "Polite wording found"
    return 0.5, "No courteous wording found"


def grammar_problems(text):
    """Each problem as (message, places in the text)."""
    problems = []
    for start in [0] + [m.end() for m in re.finditer(r"(?<=[.!?])\s+|\n+", text)]:
        first = re.compile(r"\S+").match(text, start)
        if first and first[0][0].islower():
            word = first[0].strip(",.")
            problems.append((f'"{word}" needs a capital letter', [(start, start + len(word))]))
    problems += [(f'"{m[1]}" is repeated', [m.span()]) for m in re.finditer(r"\b(\w+) \1\b", text, re.I)]
    small_i = [m.span() for m in re.finditer(r"\bi\b", text)]
    if small_i:
        problems.append(('"i" needs a capital letter', small_i))
    # Skip names, codes and numbers: only check words written in lower case.
    words = {}
    for m in re.finditer(r"(?<![\w'@./-])[a-z]{3,}(?![\w'@/-])", text):
        words.setdefault(m[0], []).append(m.span())
    return problems + [(f'Spelling: "{w}"', words[w]) for w in sorted(_spelling.unknown(words))]


def grammar(agent_text):
    problems = [message for message, _ in grammar_problems(agent_text.strip())]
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


def marks(comments):
    """For each comment, the words behind the scores as [start, end, kind, note].

    kind is "good", "bad" or "alert" (the customer escalated). Marks never overlap:
    a problem comes first, then escalation, then polite wording.
    """
    blunt_ticket = any(found("blunt", c["text"]) for c in comments if c["from"] == "agent")
    escalated = False  # waiting for the agent's first reply to an escalation
    checked = False  # only the first escalation is scored
    result = []
    for c in comments:
        text, spans = c["text"], []
        if c["from"] == "customer":
            if not checked and is_escalation(text):
                spans += [(s, e, "alert", "Escalation: customer escalated") for _, s, e in places("escalation", text)]
                escalated = checked = True
        else:
            spans += [(s, e, "bad", f"Grammar: {message}") for message, at in grammar_problems(text) for s, e in at]
            spans += [(s, e, "bad", "Tone: blunt wording") for _, s, e in places("blunt", text)]
            if escalated:
                spans += [(s, e, "good", "Escalation: agent took ownership") for _, s, e in places("ownership", text)]
                escalated = False
            if not blunt_ticket:
                spans += [(s, e, "good", "Tone: polite wording") for kind in ("courteous", "ownership")
                          for _, s, e in places(kind, text)]
        kept = []
        for span in spans:
            if all(span[1] <= k[0] or span[0] >= k[1] for k in kept):
                kept.append(span)
        result.append([list(k) for k in sorted(kept)])
    return result


def score_ticket(ticket):
    agent_text = "\n".join(c["text"] for c in ticket["comments"] if c["from"] == "agent")
    customer_text = "\n".join(c["text"] for c in ticket["comments"] if c["from"] == "customer")
    result = {}
    for name, (score, reason) in {"tone": tone(agent_text), "grammar": grammar(agent_text),
                                  "escalation": escalation(ticket["comments"])}.items():
        result[name] = {"score": score, "reason": reason}
    mood = sentiment(customer_text)
    result["sentiment"] = "Positive" if mood >= 0.05 else "Negative" if mood <= -0.05 else "Neutral"
    result["marks"] = marks(ticket["comments"])
    result["appreciation"] = bool(found("appreciation", customer_text))
    return result
