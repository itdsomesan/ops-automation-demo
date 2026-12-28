# The full version I built

The project you can download here is the small version. This page shows the whole thing, as it ran in March 2026. I built it in a few days for a job interview.

The company, the clients and the jobs are made up. No company has used it for real work.

## What's different

| Part | On this page's project | In the full version |
|---|---|---|
| Dashboard | A web page anyone can open | Metabase, reading a database |
| Job sheet | A file | A Google Sheet, so the numbers can change |
| Morning check | A file to import, plus the same check in Python | Running in n8n, every morning at 7 |
| Email | Needs your Gmail | Sent by itself when there are stuck jobs |
| Telegram assistant | A file to import | Answering questions on my phone |

## How it fits together

```mermaid
flowchart TD
    S[Job sheet in Google Sheets] --> C[Morning check in n8n, at 7]
    C -->|stuck jobs found| E[Email to the manager]
    C -->|nothing stuck| N[No email]
    Q[A question on Telegram] --> A[AI assistant]
    A -->|reads and updates| S
    A -->|sends| M[Email]
    A -->|fetches| D[Metabase dashboard]
    A --> R[Answer on Telegram]
```

## The morning check

1. At 7 it reads every job in the sheet.
2. It keeps the finished ones with no order number.
3. It counts them and works out roughly how much money is stuck, from the average bill.
4. It emails the list. If nothing is stuck, it sends nothing.

![The morning check, with a green tick on every step](screenshots/alert-workflow.png)

## The Telegram assistant

You write to it like you would to a colleague. Each circle is something it can use.

![The assistant with its AI model, its memory and its tools](screenshots/agent-workflow.png)

| Circle | What it's for |
|---|---|
| Anthropic Chat Model | The AI that reads the question and writes the answer (Claude) |
| Postgres Chat Memory | Remembers the conversation, so "and the second one?" makes sense |
| Get rows | Reads the job sheet |
| Append or update row | Changes the job sheet, such as adding a missing order number |
| Gmail | Sends an email |
| HTTP Request (two) | Fetch the dashboard |

Two answers from my own tests:

| You ask | It answers |
|---|---|
| ![Asking what jobs are stuck](screenshots/agent-chat.png) | ![The answer, with the oldest jobs and the clients](screenshots/agent-answer.png) |

## Asking before it sends

I told the assistant to ask me before sending an email. Sometimes it didn't. So I tried a real approval step in n8n, which stops and waits for a person:

<img src="screenshots/agent-approval-step.png" width="320" alt="An approval step before the email">

I tested that step, but the file you can download has only the instruction to ask first. If you use it with real jobs, put the approval step before the email and before any change to the sheet.

## What was wrong with it

- **It counted 37 stuck jobs. The right number is 12.** It had counted jobs that weren't finished yet. That's fixed here.
- **The AI counted a long list wrong.** It said 67 jobs weren't finished. The sheet says 127.
- **It didn't check who was writing to it.** Anyone who found the bot could have asked about the jobs. [What to do about it](README.md#is-it-safe).

## If I built it for a real company

- The database does the counting. The AI only explains.
- A person presses "approve" before any email or change.
- Only named people can write to the assistant.
- The dashboard sits behind a sign-in.

## Everything it was built with

| Part | Tools |
|---|---|
| Automation | n8n |
| AI | Claude. I also tried a model on my own server, which took 30 to 60 seconds to answer instead of 3 to 5 |
| Data | Google Sheets, SQLite for the dashboard, Postgres for the assistant's memory |
| Dashboard | Metabase |
| Messages | Telegram, Gmail |

[Back to the project](README.md)
