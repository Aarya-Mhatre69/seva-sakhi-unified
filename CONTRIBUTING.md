# Contributing to Seva Sakhi

Thank you for helping. This project exists so that people who cannot easily read or type can still use government services, so small, careful contributions matter a lot. You do not need to be a programmer: Marathi proofreading, testing with real users, and documentation are all valuable.

## Ways to help

| You are... | Start here |
|---|---|
| A **Marathi speaker** | Proofread the wording in `docs/marathi_strings.csv`, or record sample sentences with `docs/RECORDING_SCRIPT.md`. |
| A **backend developer** | Issues labelled `backend`, `security`, `speech`. |
| A **frontend or accessibility** person | Issues labelled `frontend`, `accessibility`. |
| Someone who knows a **government scheme** | Add or verify a scheme pack (issue label `scheme-pack`). |
| Someone with **no code experience** | Try the demo and open a bug report, or review the docs. |

Look for the `good first issue` and `help wanted` labels.

## Set up

```bash
git clone https://github.com/Aarya-Mhatre69/seva-sakhi-unified.git
cd seva-sakhi-unified
python -m venv .venv && source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                                    # Windows: copy .env.example .env
python -m pytest -q
python -m uvicorn app.main:app --port 8000
```

Demo mode needs no keys. Never commit `.env` or any key.

## Making a change

1. Comment on the issue so nobody duplicates your work.
2. Create a branch: `git checkout -b short-description`.
3. Keep the change small and focused. Match the style of the code around it.
4. Add or update tests. Run `python -m pytest -q`; it must pass.
5. For anything the user sees, check **both English and Marathi** and a phone-width screen (375 px, no sideways scrolling).
6. Open a pull request using the template. Explain what changed and how you checked it.

## Ground rules

- **Marathi first.** New user-facing text needs a Marathi version. If you are not sure it is natural, say so in the pull request so a native speaker can check it.
- **No real personal data.** Use fake names, phone numbers and Aadhaar-style numbers in tests, issues and screenshots.
- **No secrets.** Do not paste API keys, officer keys or recordings of real people.
- **Be honest about data.** Scheme rules stay marked `verified: false` until someone checks them against an official order and links it.
- **Privacy by default.** Do not add logging of names, numbers or audio.
- **Accessibility.** Keyboard use, readable contrast, and large touch targets are requirements, not extras.

## Reporting a security or privacy problem

Please do not open a public issue. See [SECURITY.md](SECURITY.md).

## Code of conduct

Everyone is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
