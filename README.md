# Support Ticket Quality Review

Semi-automated quality scoring for support tickets. Python and the Zendesk API handle the routine language checks, and a reviewer scores what needs judgement.

> **Provenance.** The original tool was a team effort in a support operation. I designed the scorecard, scoring rubrics and ticket selection rules, gave the design inputs for the screens, and set up the Zendesk API access and webhooks. Colleagues wrote the application code. This repository is a rebuild with synthetic data. It contains no employer code, data or names.

| | |
|---|---|
| **Problem** | Team leads scored 10 to 15 tickets a month by hand. One team of 10 used a paid tool |
| **Approach** | Automatic scores for tone, grammar and escalation, reviewer scores for the rest, one weighted scorecard and a must-pass security check |
| **Result in the original** | Went live, saved about $12,000 a year in licences, extended to 100+ support agents |
| **Output** | Monthly scores by agent, team and department, coaching areas, Excel download |
| **Full specification** | [Business Requirements Document](docs/BRD.md) |

## The demo

![Demo: the ticket list, the conversation, and a scorecard that separates the lead's scores from the automatic ones](docs/images/demo.png)

**Try it:** download `quality-review.html` and open it in a browser. No setup is needed.

1. The first ticket, **Bill missing again**, is open. Tone, grammar and escalation are already scored, and the words behind the scores are highlighted in the conversation.
2. Choose **Pass** in the security check, then score the four items under **You score these**. A low score asks for a reason.
3. Open **Two bills for one month**. The agent sent another customer's bill. Choose **Fail** in the security check to see the ticket become 0.
4. Use **View as** to switch to an agent or the admin.

## Features

- Weekly random selection, with a number for each ticket category
- Automatic tone, grammar and escalation scores, each with a reason and the exact words highlighted
- Must-pass security check: a fail makes the whole ticket 0, whatever the other scores are
- A reason from a short list for every low score, used in coaching and reports
- Weights that a team lead can change, without altering past reviews
- Monthly release of scores to an agent inbox, then a lock
- Disputes, with the old score, the decision and the reply kept
- Roles for agent, team lead and admin
- Date, month and year filters, coaching view and five Excel reports
- Skip with a reason, a target score and customer sentiment

The automatic weekly selection, roles, inbox, disputes, skips, target and adjustable weights were added in this rebuild, and so were the word highlights and the list of reasons. The original scorecard had a security field that marked the whole ticket 0 or low.

## The problem in one picture

![Current process and where it falls short](docs/images/current-process.png)

## Architecture

![Solution architecture](docs/images/solution-architecture.png)

Blue is an automatic check, orange is a person's decision and green is a fixed rule. The dashed red line is the dispute path. Parts marked "Added in rebuild" were not confirmed in the original.

In this repository the wording list is a CSV file, and reviews are stored in the browser instead of a database.

## Design decisions

| Decision | Alternative | Why |
|---|---|---|
| Automate only language and escalation checks | Score everything automatically | Accuracy needs product knowledge, and a wrong score affects a person |
| Show a reason for every automatic score | Show the number only | The reviewer can check it quickly and the agent can learn from it |
| Security check as a gate, without a weight | One more weighted item | With a weight, a ticket that leaked customer details could still score 90% |
| Rules and small packages | A large language model | Free, repeatable, and ticket text stays on the machine. The trade-off is missing subtle rudeness |
| Three-step scale: 0, 0.5, 1 | 1 to 10 | Fewer steps make two reviewers more likely to agree |
| Leave out criteria that do not apply | Give full marks | A ticket without an escalation should not raise the score |
| Fixed random draw for each week and category | Lead picks tickets | Avoids selection bias. The lead can still skip a ticket with a reason, and the skip appears in a report |
| Store the weights with each review | Recalculate with new weights | A past score never changes without a dispute |
| Lock scores after release | Allow edits | Every later change has a reason and a record |

## Evaluation

24 hand-labelled synthetic messages, 8 per check. Run `python check_autoscore.py`.

| Check | Correct |
|---|---|
| Tone | 6 of 8 |
| Grammar | 6 of 8 |
| Escalation | 7 of 8 |

This set is small and only shows typical errors. The script prints each one. The automatic criteria carry 10% of the final score.

## Run it

**Windows:** install Python from python.org, then double-click `run.bat`.

**Any system**

```
pip install -r requirements.txt
python build_review.py
python -m unittest
```

**With your own Zendesk data**

1. Copy `config.example.json` to `config.json`. Add your subdomain, month and ticket field IDs.
2. Set the `ZENDESK_TOKEN` environment variable to an OAuth access token with read access.
3. Run `python fetch_zendesk.py`, then `python build_review.py my_tickets.json`.

The generated page then contains real ticket text, so do not publish it. The download was tested against a simulated Zendesk server, not a live account.

## Repository map

| File | Purpose |
|---|---|
| `fetch_zendesk.py` | Downloads a random pool of solved tickets per agent for one month |
| `autoscore.py` | Scores tone, grammar and escalation, with reasons and the words to highlight |
| `build_review.py`, `template.html` | Build the review page |
| `data/scorecard.json` | Criteria, weights, reasons for low scores and coaching tips |
| `data/settings.json` | Default weekly tickets, agent access and the security check |
| `data/phrases.csv` | The team's wording list |
| `check_autoscore.py`, `test_tool.py` | Accuracy check and unit tests |

## Limitations and next steps

The roles in the demo only switch the view. There is no sign-in, so do not use it for real access control.

1. Add sign-in, a shared database and roles enforced on the server
2. Calculate turnaround time from ticket timestamps
3. Warn the lead when a reply contains an account number or password. The lead still decides
