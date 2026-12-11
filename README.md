# Financial App security practice · Day 4 Session 1

A small made-up Financial App for practising a **read-only security review** with an AI agent.
All users, prices and keys are fake. It runs on your computer only and never goes online.

## Folder layout

```
day4-practice-app/
├── REVIEW_PROMPT.md        the prompt for the agent review
├── run.py                  start the app
├── .env / .env.example     server settings (fake values)
├── data/seed.json          sample users, prices and settings
├── financial_app/
│   ├── config.py           app settings
│   ├── db.py               SQLite database (created in data/ on first run)
│   ├── auth.py             sign-in and sessions
│   ├── routes.py           which URL runs which code
│   ├── server.py           tiny web server
│   ├── services/           prices, watchlist, reports, settings
│   ├── templates/          the web page
│   └── static/             browser script and styles
└── tests/                  normal-use checks
```

## Run it

Python 3.10 or newer. Nothing to install.

```
python3 run.py
```

Open http://127.0.0.1:8000 and sign in as **sari** (viewer) or **budi** (admin).
The practice password for both is `practice`. Stop with Ctrl+C.
To start over, delete `data/app.db`.

## Check normal use

```
python3 -m unittest
```

All 6 tests should pass before and after any fix.

## Review it with an agent

Copy the prompt in [REVIEW_PROMPT.md](REVIEW_PROMPT.md) into your AI agent after setting it to read-only.

## Rules for the review

- Work on your own copy of this folder.
- Let the agent **read** files only. No edits until you approve one small fix.
- Don't ask the agent to scan, attack or probe this app or any website.
- Every finding needs a file, a line number and a short quote.
