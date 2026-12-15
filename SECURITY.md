# Security and privacy

Seva Sakhi handles sensitive information (names, phone numbers, voice recordings, Aadhaar-related details). We take reports seriously.

## Reporting a problem

Please **do not open a public issue** for a vulnerability or a privacy leak. Use GitHub's private reporting instead: open the **Security** tab of this repository and choose **Report a vulnerability**. Please include what you found, how to reproduce it, and what could go wrong.

## What the project does today

- Scheme help keeps **no audio**. Question text is logged only with digits and emails masked.
- A **grievance recording is stored only after the citizen agrees**, and only a person with the officer key can play it. The consent screen says that the voice goes to an outside speech service (Sarvam or Bhashini) and the text may go to an outside AI service.
- The officer key is sent in a request header, never in the URL, and the officer endpoints are rate limited.
- **Rate limits** protect the speech, question, registration and officer endpoints (see `app/ratelimit.py`). They count per client inside one server process, so on serverless hosting each instance counts separately: this slows abuse but is not an exact cap. Tune them with `RATE_LIMIT_SCALE`. Use a long random `OFFICER_KEY`.
- **Emergency advice:** a complaint that describes danger to life (checked with a fixed word list, without any AI) is marked critical and the person is told to call 112.
- Kagad Vachak does not store the photo or text a person shows it.
- Keys live in `.env`, which is never committed.

## Known gaps (help wanted, see the issues)

- No retention or deletion policy for grievance records and recordings.
- Rate limits are per process, not shared between servers.
- Names spoken in free text are not masked in request logs.
- Free AI models (if used for sorting grievances) may keep what is sent to them. Do not use them with real citizens' complaints.
- The officer view uses one shared key.
- The emergency word list is a safety net, not a classifier: it can raise a false alarm and can miss unusual wording.

## Rules for contributors

Never commit API keys, `.env` files, databases or recordings. Use fake data in tests, issues and screenshots.
