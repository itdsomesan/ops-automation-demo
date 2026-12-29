# Money stuck: find the jobs nobody billed

A company finishes a job, but someone forgot to write down the client's order number, so the bill never goes out. This project finds those jobs every morning, and lets you ask about any job in a chat.

> **This is the small version.** The dashboard works straight away. The morning email and the Telegram assistant are here as files, and they need your own accounts. [See the full version](#the-full-version-i-built).

### [▶ Open the dashboard](https://itdsomesan.github.io/ops-automation-demo/)

Nothing to install. It works on a phone too.

[![The dashboard, with 12 finished jobs that can't be billed](screenshots/demo-dashboard.png)](https://itdsomesan.github.io/ops-automation-demo/)

> **Real or made up?** I built it and it ran. The company, the clients and the jobs are made up. The screenshots are from my own tests in March 2026, when I built the first version in a few days for a job interview. I changed the names in them.

## What it's for, and what it's not

- **Good for:** seeing how to find finished jobs that can't be billed yet, and as a start for building your own.
- **Not for:** replacing your accounts program. It doesn't send bills, and the dashboard shows made-up jobs, not yours. The chat assistant needs a real "approve" button before you use it at work.

## The problem

A company that fits fire and security alarms does hundreds of jobs. Engineers are busy, so boxes on the job sheet stay blank. One blank box, the client's order number, is enough to stop the bill, and nobody notices.

## How it works

### 1. Every morning at 7, it checks all the jobs

It reads the job sheet and keeps the finished jobs with no order number. The green ticks show that each step worked. The version here finds 12.

The picture is from the first version, in March 2026. It found 37, because it also counted jobs that weren't finished yet. That's fixed.

![The morning check, with a green tick on every step](screenshots/alert-workflow.png)

### 2. It sends an email with the list

The manager sees how many jobs are stuck, roughly how much money that is, and which jobs to fix:

> **12 finished jobs can't be invoiced: the PO number is missing.**
> Estimated value: about £11,900 (average invoice £992)
>
> - JOB-1273, Westmoor Cargo Centre, finished 2025-10-02
> - JOB-1091, Sprintline Manchester, finished 2025-10-10
> - and 10 more

### 3. You can ask it questions

Send a message on Telegram, like you would to a colleague. It reads the job sheet and answers.

| You ask | It answers |
|---|---|
| ![Asking what jobs are stuck](screenshots/agent-chat.png) | ![The answer, with the oldest jobs and the clients](screenshots/agent-answer.png) |

### 4. The dashboard shows the whole picture

Jobs on time, where each job is, the biggest clients, who has the most work and what people forget to fill in. [Open it](https://itdsomesan.github.io/ops-automation-demo/).

## The full version I built

In March 2026 I had all of it running together, in a few days, for a job interview.

| Part | What it does | Small version | Full version |
|---|---|---|---|
| Dashboard | Shows the important numbers | Yes, as a web page | Yes, in Metabase |
| Job sheet | Where the jobs are written down | A file with made-up jobs | A Google Sheet |
| n8n | Runs the checks and the assistant | Two files to import | Running, every morning at 7 |
| Email | Sends the list of stuck jobs | Needs your Gmail | Yes |
| Telegram assistant | Answers questions, changes the sheet, sends emails | Needs your accounts | Yes |

It used made-up jobs too. No company has used it for real work.

**[See the full version, with pictures](FULL-VERSION.md)**

## Is it safe?

**The dashboard, yes.** It's a plain web page with made-up jobs. It has no sign-in, because there is nothing private in it. Don't publish one with your real clients on it.

**The morning email** reads the job sheet and sends one email, to the address you set.

**The Telegram assistant needs care before you use it with real jobs:**

- **It doesn't check who is writing.** Anyone who finds your bot could ask about your jobs. In n8n, open the Telegram Trigger and allow only your own user ID.
- **It can change the job sheet and send emails.** It's told to ask first, but sometimes it didn't. Put a real "approve" button before both, or take those two tools out.
- **It sends the jobs to an online AI** to write the answer. Ask before you do that with a client's data.

There are no passwords, accounts or addresses in the files.

## Check it yourself

Open the [dashboard](https://itdsomesan.github.io/ops-automation-demo/) and find these three answers:

1. **How many finished jobs can't be billed?** 12
2. **Which month had the fewest jobs done on time?** December: 27 of 40, or 68%
3. **Which client pays the most?** Silverbrook Parks, £391,499 a year

**Good with numbers?** Every number on the dashboard is counted a second time, straight from the [job sheet](data/jobs.csv), by a [separate test](tests/test_numbers.py). In total 37 jobs have no order number: 12 are finished and stuck, 17 aren't finished yet, and 8 were billed without one.

## What I learned

- **Let the computer count, not the AI.** AI is good at explaining, but don't trust it to count a long list. The chat answer above says 67 jobs aren't finished. The job sheet here says 127. Next time the database counts and the AI explains.
- **Say what you count.** My first email said 37 finished jobs were stuck. It had also counted jobs that weren't finished, so the real number is 12.
- **Asking the AI to wait isn't enough.** I told it to ask before sending an email, and sometimes it didn't. A real "approve" button is safer.
- **Don't type numbers in by hand.** Two tables on my first dashboard were typed in and didn't match the jobs, and the email used a guess of £450 a job. Now every number is calculated.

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
python3 -m unittest discover tests
```

On Windows, type `python` instead of `python3`.

It loads the jobs, runs the queries in `sql/`, prints the alert and builds `docs/index.html`.

### Folders

- `data/` the made-up jobs, clients and engineers
- `sql/` one query for each part of the dashboard
- `n8n/` the two workflows, without accounts or addresses. Import them and connect your own
- `docs/` the dashboard
- `tests/` counts everything again and compares it with the page
- `screenshots/` the project running

### Problems I solved

- Blank cells in Google Sheets aren't empty text. The filter needs the "is empty" check.
- A local model took 30 to 60 seconds to answer. Claude took 3 to 5.
- Sending all 358 rows hit the rate limit.
- Telegram rejected bold text from the agent, so it writes plain text.

### Known limits

- It's a demo, not a system a client uses.
- The morning check and the agent need your own accounts.
- The changed calculation in the morning check was tested with the job sheet, not yet inside n8n.

</details>
