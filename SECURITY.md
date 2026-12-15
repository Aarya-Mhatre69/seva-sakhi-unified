# Security and privacy

Seva Sakhi handles sensitive information (names, phone numbers, voice recordings, Aadhaar-related details). We take reports seriously.

## Reporting a problem

Please **do not open a public issue** for a vulnerability or a privacy leak. Use GitHub's private reporting instead: open the **Security** tab of this repository and choose **Report a vulnerability**. Please include what you found, how to reproduce it, and what could go wrong.

## What the project does today

- Scheme help keeps **no audio**. Question text is logged only with digits and emails masked.
- A **grievance recording is stored only after the citizen agrees**, and only a person with the officer key can play it.
- The officer key is sent in a request header, never in the URL.
- Kagad Vachak does not store the photo or text a person shows it.
- Keys live in `.env`, which is never committed.

## Known gaps (help wanted, see the issues)

- **No rate limiting** on the speech, registration and officer endpoints. Anyone who deploys this publicly can have their speech credits used up or their database flooded.
- **Consent wording is incomplete.** The grievance consent does not yet say that the voice goes to an outside speech service and the text to an outside AI service.
- **No emergency advice.** A complaint about danger to life does not yet tell the person to call 112.
- No retention or deletion policy for grievance records and recordings.
- Names spoken in free text are not masked in request logs.
- Free AI models (if used for sorting grievances) may keep what is sent to them. Do not use them with real citizens' complaints.
- The officer view uses one shared key.

## Rules for contributors

Never commit API keys, `.env` files, databases or recordings. Use fake data in tests, issues and screenshots.
