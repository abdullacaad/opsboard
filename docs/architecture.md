# Design decisions
The diagram is in the [README](../README.md#architecture).

- **Polling, not WebSockets:** simpler to test and enough for data that changes every few seconds.
- **SQLAlchemy and `DATABASE_URL`:** SQLite by default, PostgreSQL by changing the URL.
- **One API process:** metric history and alert streaks live in memory, so extra workers would disagree.
- **Labelled data:** metrics, alerts and logs say whether they are real or simulated; the UI says when it shows demo data.
- **No schema migrations:** tables are created at startup. A schema change needs a migration tool or a fresh database.
