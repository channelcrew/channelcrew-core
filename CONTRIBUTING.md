# Contributing

Thank you. Small, focused changes are easiest to accept. For a larger idea, open an issue first.

## Set up

    python -m venv .venv
    .venv/bin/pip install -e ".[dev]"      # Windows: .venv\Scripts\pip
    .venv/bin/python -m pytest

## Rules

- Add a test for what you change. Tests must never contact a real service.
- Never commit keys, tokens, account names or personal data. Use placeholders such as `@your_channel`.
- No feature that breaks a platform's rules, fakes engagement, or runs Instagram through a browser.
- Anything that automates another site must be off by default and explained in `WARNINGS.md`.
- Docs must separate what works today from what is planned.
- Write in plain language.
