# Money stuck: find the jobs nobody billed

A company finishes a job, but someone forgot to write down the client's order number, so the bill never goes out. This project finds those jobs every morning, and lets you ask about any job in a chat.

### [▶ Open the dashboard](https://itdsomesan.github.io/ops-automation-demo/)

Nothing to install. It works on a phone too.

[![The dashboard, with 12 finished jobs that can't be billed](screenshots/demo-dashboard.png)](https://itdsomesan.github.io/ops-automation-demo/)

> **Real or made up?** I built it and it ran. The company, the clients and the jobs are made up. The screenshots are from my own tests in March 2026, when I built the first version in a few days for a job interview. I changed the names in them.

## The problem

A company that fits fire and security alarms does hundreds of jobs. Engineers are busy, so boxes on the job sheet stay blank. One blank box, the client's order number, is enough to stop the bill, and nobody notices.

## How it works

### 1. Every morning at 7, it checks all the jobs

It reads the job sheet and keeps the finished jobs with no order number. The green ticks show that each step worked. In this test it read 358 jobs and found 37.

![The morning check, with a green tick on every step](screenshots/alert-workflow.png)

### 2. It sends an email with the list

The manager sees how many jobs are stuck, roughly how much money that is, and which jobs to fix.

<img src="screenshots/alert-email.png" width="620" alt="The email with 37 jobs and an estimate of 16,650 pounds">

### 3. You can ask it questions

Send a message on Telegram, like you would to a colleague. It reads the job sheet and answers.

| You ask | It answers |
|---|---|
| ![Asking what jobs are stuck](screenshots/agent-chat.png) | ![The answer, with the oldest jobs and the clients](screenshots/agent-answer.png) |

### 4. The dashboard shows the whole picture

This is the first one I made. The link at the top opens the newer one.

![The first dashboard](screenshots/dashboard.png)

## Check it yourself

Open the [dashboard](https://itdsomesan.github.io/ops-automation-demo/) and find these three answers:

1. **How many finished jobs can't be billed?** 12
2. **Which month had the fewest jobs done on time?** December, with 68 out of 100
3. **Which client pays the most?** Silverbrook Parks, £391,499 a year

**Why does the email say 37 and the dashboard 12?** The email and the chat read a different copy of the job sheet from the one saved here, so their numbers are different.

## What I learned

- **Let the computer count, not the AI.** AI is good at explaining, but it can miscount a long list. Next time the database counts and the AI explains.
- **Asking the AI to wait isn't enough.** I told it to ask before sending an email, and sometimes it didn't. A real "approve" button is safer.
- **Don't type numbers in by hand.** Two tables on my first dashboard were typed in and didn't match the jobs. In the new one every number is calculated.

## Words used here

| Word | Meaning |
|---|---|
| Order number (PO number) | The client's reference for a job. Many companies won't pay a bill without it |
| Dashboard | One page that shows the important numbers |
| On time (SLA) | Done within the hours promised to the client |
| Agent | An AI that can look things up and do tasks, not only chat |

<details>
<summary><b>For developers</b></summary>

### Built with

| Part | Tools |
|---|---|
| Morning check and email | n8n, Google Sheets, Gmail |
| Telegram agent | n8n, Claude, Postgres for memory |
| First dashboard | Metabase, SQLite |
| Dashboard in this repo | Python and SQL, no other packages |

![The agent workflow](screenshots/agent-workflow.png)

I tested an approval step before each email. In the exported version the agent shows a preview in the chat and waits for a yes.

<img src="screenshots/agent-approval-step.png" width="320" alt="Approval step before an email">

### Run it

```bash
git clone https://github.com/itdsomesan/ops-automation-demo.git
cd ops-automation-demo
python3 demo.py
```

It loads the jobs, runs the queries in `sql/`, prints the alert and builds `docs/index.html`.

### Folders

- `data/` the made-up jobs, clients and engineers
- `sql/` one query for each part of the dashboard
- `n8n/` the two workflows, without accounts or addresses. Import them and connect your own
- `docs/` the dashboard
- `screenshots/` the project running

### Problems I solved

- Blank cells in Google Sheets aren't empty text. The filter needs the "is empty" check.
- A local model took 30 to 60 seconds to answer. Claude took 3 to 5.
- Sending all 358 rows hit the rate limit.
- Telegram rejected bold text from the agent, so it writes plain text.

### Known limits

- It's a demo, not a system a client uses.
- The morning check and the agent need your own accounts.

</details>
