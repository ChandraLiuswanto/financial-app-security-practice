# Review prompt

Use this with an AI coding agent that can **read** files in this folder only.
Turn off edits, shell commands and network access for the review.

---

Review this practice Financial App for security problems. Read only.

1. Read README.md first, then every file in financial_app/, data/ and tests/, plus .env, .env.example and .gitignore.
2. Do not edit files, install anything, run the app, or send requests to it or to any website. Only read.
3. Look for anything that could put the app or its data at risk: what error messages show visitors, where keys and secrets are kept, the difference between being signed in and being allowed to do something, how the server checks user input such as dates, and who can see or change which data.
4. For each finding, give: the area, the file and line number, a short quote with any key values removed, who could be affected and how, and one small fix.
5. Mark each finding "confirmed" (the lines show it) or "needs a person" (you could not be sure from the files alone).
6. Also list what you checked and found fine, and anything you could not check.

Stop after the list. Do not change anything until I approve one specific fix.
