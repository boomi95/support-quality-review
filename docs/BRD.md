# Business Requirements Document: Support Ticket Quality Review

| | |
|---|---|
| **Author** | Boominathan R M |
| **Version** | 3.1, portfolio edition |
| **Status** | Original tool went live. This document and repository are a rebuild |
| **Author's role in the original** | Scorecard and rubrics, ticket selection rules, design inputs, Zendesk API access and webhooks. Colleagues wrote the code |
| **Related files** | `README.md`, `quality-review.html`, `autoscore.py`, `fetch_zendesk.py` |

This document was written for a portfolio. It is not a former employer's document, and it names no company, customer or agent. Every requirement carries one of three tags so that the original work is never mixed with the rebuild:

- **Live:** part of the original tool
- **Demo:** built and tested in this repository
- **Proposed:** recommended for a production version, not built

## 1. Executive summary

Support quality was measured by team leads who read a random sample of 10 to 15 solved tickets a month and scored them by hand in a spreadsheet. Learning and Development (L&D) collected the reports from every team at month end and published them to leadership. One team of 10 used a paid quality tool instead, which cost about $12,000 a year.

The solution reads solved tickets and their comments from Zendesk through its API. It scores tone, grammar and escalation handling automatically and leaves the judgement-based criteria, such as accuracy of the answer, to the reviewer. A security lapse, such as sharing another customer's details, brings the whole ticket down. Weighted scores are tracked by agent, team and department, month on month, and can be downloaded to Excel. This edition adds weekly random selection, role-based access, an agent inbox and disputes.

**Outcome of the original:** the tool went live, replaced the paid licences of the first team (about $12,000 a year) and was then extended to the wider customer support organisation of more than 100 agents. No figures for reviewer time or change in quality scores are available, so none are claimed.

## 2. Context

### 2.1 Stakeholders

| Stakeholder | Need |
|---|---|
| Team lead (reviewer) | Review tickets quickly and give fair, specific feedback |
| Support agent | Know what was scored, why, and what to improve |
| L&D | One comparable score across teams and clear coaching topics |
| Leadership | A reliable monthly view of support quality |

### 2.2 Current process and where it falls short

![Current process: a team lead picks solved tickets, scores them by hand in a spreadsheet, and L&D publishes the combined result at month end. One team uses a paid tool](images/current-process.png)

| Limitation | Effect |
|---|---|
| 1. Only 10 to 15 tickets are checked a month | A small sample can misrepresent an agent or a team |
| 2. Every check is done by hand | Reviewer time goes into routine checks such as spelling |
| 3. Each team keeps its own spreadsheet | L&D has to combine files, and trends are hard to follow |
| 4. Results are published only at month end | Leadership sees a problem weeks after it starts |
| 5. The paid tool covers one team of 10 | About $12,000 a year, and each added user adds licence cost |

### 2.3 Problem statement

> Reviewers spend the same manual effort on routine language checks as on the technical answer, which matters most. The sample stays small, and scores sit in separate files until month end. A paid tool solves this for one team, but its licence cost grows with every agent added.

## 3. Goals and non-goals

| Goal | Metric | Original result | Target for next version |
|---|---|---|---|
| Reduce licence cost | Yearly spend on quality tools | About $12,000 saved | Keep at zero *(proposed)* |
| Cover every team | Support agents in the tool | From 10 to more than 100 | All agents *(proposed)* |
| Reduce manual checking | Reviewer minutes per ticket | Not available | 30% lower than a timed baseline *(proposed)* |
| Review more tickets | Tickets reviewed per agent per month | Not available | At least 10 *(proposed)* |
| Score consistently | Agreement between two reviewers on the same ticket | Not available | 85% *(proposed)* |
| Make coaching specific | Agents with a named strong and weak area | Available in the tool | 100% *(proposed)* |

**Non-goals:** replying to customers, changing tickets, replacing the reviewer's judgement, or using the score alone for pay or disciplinary decisions.

## 4. User stories

| ID | As a | I want to | So that |
|---|---|---|---|
| US-1 | Team lead | select a team and an agent and see their solved tickets | I can start without searching in Zendesk |
| US-2 | Team lead | see tone, grammar and escalation already scored | I can spend my time on the technical answer |
| US-3 | Team lead | see the reason for each automatic score and change it | a wrong automatic score does not reach the agent |
| US-4 | Agent | read a score and comment for each reviewed ticket | I know exactly what to improve |
| US-5 | L&D | compare months, agents and teams in one place | I can plan training on real gaps |
| US-6 | Leadership | download the result to Excel | I can use it in the monthly review |
| US-7 | Team lead | set how many tickets are picked from each category every week | the sample covers the issues that matter |
| US-8 | Agent | receive my scores in an inbox and dispute one | I can correct a mistake with a reason |
| US-9 | Admin (L&D) | control who sees what | scores stay with the right people |
| US-10 | L&D | fail a whole ticket when customer details are not kept safe | a serious lapse is never hidden by good marks elsewhere |

## 5. Functional requirements

| ID | Requirement | Acceptance criteria | Priority | Status |
|---|---|---|---|---|
| FR-1 | Read solved tickets and comments through the Zendesk API | All public comments are loaded in order | Must | Live |
| FR-2 | Connect Zendesk with a dedicated user, an API token and webhooks | The tool can read tickets and is alerted by Zendesk | Must | Live. The demo has no webhook |
| FR-3 | Filter by team and assignee | Only that agent's solved tickets are listed | Must | Live |
| FR-4 | Show the subject and a link to the ticket | The link opens the same ticket in Zendesk | Must | Live |
| FR-5 | Score tone, grammar and escalation automatically | Every ticket opens with these scores filled in | Must | Live |
| FR-6 | Add the team's own wording list to the automatic checks | A new phrase works without a code change | Should | Live |
| FR-7 | Leave accuracy and similar criteria blank for the reviewer | The review cannot be saved while one is blank | Must | Live. Save rule: Demo |
| FR-8 | Add reviewer comments | The comment is saved with the review | Must | Live |
| FR-9 | Track scores month on month by agent, team and department | All three levels appear in one view | Must | Live |
| FR-10 | Download the result to Excel | The file opens with scores and comments | Must | Live |
| FR-11 | Show strong and weak areas for coaching | Each reviewed agent has a strongest area | Should | Live |
| FR-12 | Pick random tickets every week, by category | The lead sets a number for each category, for example 5 missing bills and 2 history gaps. Refreshing the page does not change the tickets | Must | Selection rules: Live. Automatic weekly draw: Demo |
| FR-13 | Skip a selected ticket | A reason is required, the skip appears in a report and another ticket is picked if available | Should | Demo |
| FR-14 | Target score | The admin sets it. Scores below it are highlighted | Should | Demo |
| FR-15 | Show customer sentiment | Each ticket is marked positive, neutral or negative. It does not affect the score | Could | Demo |
| FR-16 | Show the reason and the points for each score | Every automatic score has a reason, and every criterion shows its points, for example 17.5 of 35 | Should | Demo |
| FR-17 | Allow the reviewer to change an automatic score | The screen marks it as changed | Must | Demo |
| FR-18 | Role-based access | Agents can view, only the team lead can change scores, admin manages settings | Must | Demo |
| FR-19 | Send a month's scores to agents | Scores reach each agent's inbox and are then locked | Must | Demo |
| FR-20 | Let an agent dispute a score | The lead accepts with a new score, or declines with a reply. The old score is kept | Must | Demo |
| FR-21 | Change the scorecard weights | The total must be 100. Saved reviews keep their old weights | Should | Demo |
| FR-22 | Filter by date, month or year | Lists, scores, coaching and reports use the same filter | Must | Demo |
| FR-23 | Reports section | Five Excel reports, separately or in one file | Must | Demo |
| FR-24 | Notify agents by email or Slack | A message is sent when scores are released | Could | Proposed |
| FR-25 | Neutral decision on repeat disputes | An agent can reopen a declined dispute once, and L&D decides | Should | Proposed |
| FR-26 | AI review of open questions | A language model answers yes or no with a reason, and summarises the ticket. The lead confirms | Could | Proposed |
| FR-27 | Calibration sessions | Two leads score the same ticket and see the difference | Should | Proposed |
| FR-28 | Security check | The lead marks pass or fail. A fail brings down the whole ticket, whatever the other scores are | Must | Security field that marks the ticket 0 or low: Live. Exact rule, always 0: Demo |
| FR-29 | Highlight the words behind an automatic score | Polite, problem and escalation wording is coloured in the conversation | Should | Demo |
| FR-30 | Ask for a reason for a low score | A lead's score below 1 needs a reason from a short list. The most common reason appears in coaching | Should | Demo |

## 6. Non-functional requirements

| ID | Area | Requirement | Status |
|---|---|---|---|
| NFR-1 | Safety | Access to Zendesk is read-only | Demo |
| NFR-2 | Privacy | Tickets are scored on the user's machine and not sent to an outside AI service | Demo |
| NFR-3 | Security | The access token is read from the environment and never stored in the code | Demo |
| NFR-4 | Reliability | The download waits and tries again when Zendesk limits requests | Demo |
| NFR-5 | Access control | Users sign in, and the server enforces the roles in section 7.6. The demo only switches views and has no sign-in | Proposed |
| NFR-6 | Storage | Reviews are kept in a shared database with a change history | Proposed |

## 7. Solution design

### 7.1 Architecture

![Solution architecture: Python reads solved tickets from Zendesk, random tickets are picked every week, language is scored automatically, the team lead scores the rest, and agents can dispute a score](images/solution-architecture.png)

| Step | What happens | Who or what decides |
|---|---|---|
| 1. Read tickets | Python reads solved tickets, comments and fields through the Zendesk API | System |
| 2. Pick tickets | A random draw for each team, week and category. The lead can skip a ticket with a reason | Rule, using the lead's numbers |
| 3. Score automatically | Tone, grammar and escalation get 0, 0.5 or 1, with a reason and the words highlighted | Automatic check |
| 4. Lead scores the rest | Security check, then accuracy, process, turnaround time and fields | Team lead |
| 5. Share and coach | Scores go to the agent's inbox, monthly view, Excel and coaching | System |
| If an agent disagrees | The dispute goes back to step 4 with a reason | Team lead |

Parts marked "Added in rebuild" in the diagram, the weekly draw, lead's settings, inbox and disputes, are not confirmed as part of the original. The original also used Zendesk webhooks, while the demo downloads tickets on request. The wording list is a CSV file here instead of a Word document, and reviews are stored in the browser.

### 7.2 Scorecard

The original gave most of the weight to accuracy, process and turnaround time, about 10% to ticket fields and about 10% to tone and grammar. The exact split below is an assumption made for the demo.

| Criterion | Weight | Scored by | Question |
|---|---|---|---|
| Accuracy of the answer | 35% | Reviewer | Was the answer correct and complete? |
| Process followed | 25% | Reviewer | Were all the steps followed and files attached? |
| Turnaround time | 20% | Reviewer | Were the reply and the solution on time? |
| Ticket fields correct | 10% | Reviewer | Are the fields filled, with the right disposition? |
| Tone | 4% | Automatic | Is the wording polite and clear? |
| Grammar and spelling | 3% | Automatic | Is the writing correct? |
| Escalation handling | 3% | Automatic | Did the agent take ownership when the customer escalated? |

**Security and privacy** is a separate pass or fail check with no weight. Examples of a fail are sharing another customer's details, sharing a password or token, and not confirming who was asking. The examples are written for this demo.

### 7.3 Scoring logic

Each criterion gets 0, 0.5 or 1.

```
if security check = fail:  final score = 0
otherwise:                 final score = 100 x sum(score x weight) / sum(weight of criteria that apply)
```

- The other criteria are still scored after a security fail, so that coaching covers them too.
- With a 10% weight, a score of 1 adds 10 points and a score of 0.5 adds 5.
- Escalation handling is left out when the customer did not escalate, so an agent neither gains nor loses from it.
- A team score is the average of its reviewed tickets, not the average of its agents' scores.

### 7.4 Automatic checks in the demo

| Check | Method | 0 | 0.5 | 1 |
|---|---|---|---|---|
| Tone | Wording list | Blunt phrase found | No courteous wording | Courteous or ownership wording |
| Grammar | pyspellchecker and simple rules | Three or more problems | One or two problems | No problems |
| Escalation | Wording list and VADER sentiment | No reply, or no ownership in the first reply | Not used | Ownership in the first reply |

### 7.5 Data captured per review

| Field | Example |
|---|---|
| Ticket, team, agent, month | 5004, Data Continuity, Vikram, Dec 2026 |
| Security check | Pass, or fail with a reason |
| Score for each criterion | 0, 0.5, 1 or not counted |
| Reason for each low score | Late first reply |
| Weights at the time of scoring | 35, 25, 20, 10, 4, 3, 3 |
| Final score | 37.5% |
| Reviewer comment | Send a first update on the same day |

### 7.6 Roles

| Role | Can see | Can change |
|---|---|---|
| Agent | Scores after they are sent, own inbox and coaching. The admin chooses between all scores and own scores | Raise a dispute |
| Team lead | Own team | Scores, disputes, weights and weekly tickets |
| Admin (L&D) | All teams | Access, weights and weekly tickets, but not scores |

### 7.7 Review life cycle

| Step | Owner | Rule |
|---|---|---|
| 1. Selected | Tool | Random within each team, week and category. The lead can skip one with a reason |
| 2. Scored | Team lead | The security check and every criterion must be filled, with a reason for each low score |
| 3. Sent | Team lead | One month at a time. Scores are locked |
| 4. Read or disputed | Agent | A dispute needs a reason and names one criterion or the security check |
| 5. Decided | Team lead | Accept with a new score, or decline with a reply. An accepted security dispute becomes a pass |

## 8. Failure handling

| Situation | Behaviour | Status |
|---|---|---|
| Zendesk limits the number of requests | Wait for the time Zendesk gives, then retry up to three times | Demo |
| An automatic score is wrong | The reviewer reads the reason and changes the score | Demo |
| A lead fails the security check by mistake | The agent disputes it. If accepted, the original points count again | Demo |
| A technical word is flagged as a spelling mistake | Add it to the wording list | Demo |
| A category has fewer tickets than the weekly number | Take all of them | Demo |
| A lead sends a month before all tickets are scored | Show how many are left and ask to confirm | Demo |
| Weights are changed in the middle of a month | Saved reviews keep the weights they were scored with | Demo |
| The reviewer clears the browser data | Reviews are lost, so the demo is not suitable for production storage | Known limit |

## 9. Test results

All data is synthetic. These results describe the demo, not the original tool.

| Test | Result |
|---|---|
| Unit tests: scoring, weights, highlighted words, download and sampling | 7 of 7 passed |
| Tone check against hand labels | 6 of 8 correct |
| Grammar check against hand labels | 6 of 8 correct |
| Escalation detection against hand labels | 7 of 8 correct |
| Browser test: score, low-score reasons, security fail, save, skip, send, dispute, roles, weights, date filter, Excel | Passed |
| Final scores in the Excel report, calculated again separately | 244 of 244 matched |
| Zendesk download | Passed against a simulated server. Not tested on a live account |

The five errors show the limits of rule-based checks. Rudeness without a listed phrase, such as "I have told you this twice", is missed, and so are verb errors such as "He have confirmed". This is why the automatic criteria carry only 10% of the score and a team lead can change them.

## 10. Rollout plan

*(proposed)*

1. **Calibrate:** two reviewers score the same 20 tickets and agree on what 0, 0.5 and 1 mean.
2. **Pilot:** run one team for a month beside the spreadsheet and compare the scores.
3. **Expand:** add the other teams and retire the spreadsheets.
4. **Review:** check weights, wording list and automatic accuracy every quarter.

## 11. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| A lead decides disputes on their own scores | Medium | L&D decides reopened disputes, see FR-25 *(proposed)* |
| Agents write for the score, not the customer | High | Keep most weight on accuracy and process |
| Automatic language checks are unfair to non-native writers | High | Low weight, visible reason, reviewer can change it |
| Reviewers score differently | Medium | Calibration and clear definitions |
| A small sample is treated as proof | Medium | Show the number of tickets beside every score |
| The security check depends on the lead noticing the lapse | High | Clear examples in the scorecard. An automatic warning for account numbers and passwords *(proposed)* |
| Ticket text contains customer data | High | Local scoring, limited access, a retention rule |

### 11.1 Comparison with commercial quality tools

The feature list was checked against the public API documentation of a leading quality tool.

| Area | Common in commercial tools | This rebuild |
|---|---|---|
| Workloads | Goal per reviewer, progress, skipped tickets with a reason | Weekly number per category, progress, skip with a reason |
| Disputes | Previous and new score, comments, a separate arbitrator, reopening | Previous and new score, reason and reply. Arbitrator and reopening are proposed |
| Scorecard | Sections, weights, target score, must-pass items, reasons | Weights, target score, a must-pass check and reasons for low scores |
| Calibration | Several reviewers compared with an expert | Proposed |
| AI analysis | Yes or no criteria with feedback, sentiment, summary, topics | Rule-based checks with reasons, sentiment. The rest is proposed |

## 12. Assumptions and open questions

**Assumptions**

- The criteria weights in section 7.2 are illustrative.
- VADER and pyspellchecker were chosen for this rebuild. The original also used external packages, which may differ.

**Open questions**

1. Should turnaround time be scored automatically from ticket timestamps?
2. Should a small security lapse give a low score instead of 0?
3. How long should reviews and comments be kept?
