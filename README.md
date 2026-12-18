<div align="center">

# Seva Sakhi · सेवा सखी

**Government schemes, in the language you speak.**
*सरकारी योजना, तुमच्याच भाषेत.*

A Marathi-first voice companion that helps people get a scheme application right, understand the reply, and speak up when something goes wrong.

[![License: MIT](https://img.shields.io/badge/license-MIT-F28C28.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.12+-3776AB.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688.svg)
![Marathi first](https://img.shields.io/badge/Marathi-first-B42318.svg)
![Voice](https://img.shields.io/badge/voice-in%20%26%20out-0F1226.svg)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-16794C.svg)](CONTRIBUTING.md)
[![Good first issues](https://img.shields.io/github/issues/Aarya-Mhatre69/seva-sakhi-unified/good%20first%20issue?label=good%20first%20issues&color=7057ff)](https://github.com/Aarya-Mhatre69/seva-sakhi-unified/labels/good%20first%20issue)

[![Seva Sakhi promo: click for the 22-second video with sound](docs/assets/promo.gif)](docs/assets/promo.mp4)

<sub>Click the animation for the 22-second promo with sound ([MP4](docs/assets/promo.mp4)).</sub>

### [Try the live demo](https://seva-sakhi-unified.vercel.app) · [Watch the promo](docs/assets/promo.mp4) · [Pick an issue](https://github.com/Aarya-Mhatre69/seva-sakhi-unified/labels/good%20first%20issue)

<sub>The live demo runs on sample scheme data and is a prototype. Please do not type real personal details into it.</sub>

</div>

---

## Why this exists

In Maharashtra, many women, elders and first-time users lose benefits because every portal assumes they can read, type and navigate. A name spelled differently on Aadhaar and in the bank account gets an application rejected. They pay an agent, travel twice, and nobody tells them why.

Seva Sakhi lets them **speak Marathi instead**, and it is built so an Anganwadi worker or Setu operator can run it on any phone.

> Built for the *Seva First Innovation Challenge 2026* (Marathi-First AI, Voice Technology and Inclusive Digital Access).

## What is inside

| Module | Page | What it does |
|---|---|---|
| **Scheme help** | `/app` | Ask in Marathi and get an answer with its source, a document checklist, a spoken form-filling conversation that reads every value back, and a **Rejection Shield** that flags likely rejection reasons before you submit. |
| **Kagad Vachak** (कागद वाचक) | `/vachak` | Show a letter or SMS. It explains in spoken Marathi what it means, what to do and by when, and **warns about scams** (OTP, fees, fake links). |
| **Grievance** (Takrar Setu) | `/grievance` | Speak your complaint in Marathi, correct the text, and get a grievance number read back in Marathi words. |
| **Officer view** | `/officer` | Officers read grievances, hear recordings, and see urgency and department. Key protected. |

Everything has a speaker button, English and Marathi side by side, and an operator mode that clears the screen for the next person.

## How it fits together

```mermaid
flowchart LR
    A([Citizen speaks in Marathi]) --> B[Scheme help<br/>ask · documents · form check]
    B -->|Rejection Shield catches mistakes| C([Fix it and submit])
    B -->|Rejected or confused| D[Kagad Vachak<br/>explain the letter or SMS]
    D -->|Still wrong or unfair| E[Grievance<br/>speak · check · get a number]
    E --> F([Officer reads, listens and acts])
```

```mermaid
flowchart TB
    UI[Browser UI · plain HTML, CSS, JS · EN and Marathi] --> API[FastAPI]
    API --> SP[Speech layer<br/>Sarvam or Bhashini, with fallback]
    API --> SC[Scheme packs<br/>JSON rules + source text]
    API --> NLU[Marathi NLU<br/>numbers · yes/no · names]
    API --> GR[Grievance service]
    GR --> DB[(SQLite or Postgres)]
    GR -.optional.-> LLM[AI sorting<br/>OpenRouter]
```

## Try it in two minutes (no API keys)

```bash
git clone https://github.com/Aarya-Mhatre69/seva-sakhi-unified.git
cd seva-sakhi-unified
python -m venv .venv && source .venv/bin/activate     # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                                   # Windows: copy .env.example .env
python -m uvicorn app.main:app --port 8000
```

Open <http://localhost:8000> (or use the [live demo](https://seva-sakhi-unified.vercel.app)). With no keys it runs in **demo mode**: you type questions and the browser's own voice is used. Add a `SARVAM_API_KEY` or Bhashini credentials in `.env`, set `MOCK_MODE=0`, and speech works for real. Check your keys with `python -m tools.check_keys`.

Prefer Docker? `docker compose up --build` does the same, and [docs/DEPLOY.md](docs/DEPLOY.md) covers Postgres and deploying to a free host.

Run the tests: `python -m pytest -q`

## Built with

**Python · FastAPI · SQLAlchemy** on the server. **Sarvam** and **Bhashini** for Marathi speech to text and text to speech. A local **keyword retrieval** engine and a **declarative rules engine** for scheme answers, so scheme answers never come from a model guessing. Our own **Marathi number, yes/no and name parser**. Optional AI sorting of grievances. **Plain JavaScript**, no build step.

## An honest status

| Works today | Needs real data or work | Not built yet |
|---|---|---|
| Spoken form-filling, read-back, Rejection Shield | Official scheme documents (the bundled ones are **sample text**) | WhatsApp and phone-call channels |
| Scheme packs: a new scheme is a JSON file | Real-world Marathi accuracy numbers across dialects | Offline mode |
| Sarvam speech in and out | Bhashini checks with a live key | Grievance status tracking for citizens |
| Grievance intake and officer view | Native-speaker review of the Marathi wording | A deletion and retention policy |

Built-in safeguards: **rate limits** on the paid and sensitive endpoints, a **"call 112"** warning for complaints that describe danger to life (no AI needed), and a grievance **consent that names the outside speech and AI services**.

This is a **prototype and not an official government service**. Rule values are unverified placeholders until checked against official orders. Scheme help stores no audio; a grievance keeps its recording only after the citizen consents. Details are in [SECURITY.md](SECURITY.md).

## Add a new scheme in five steps

A scheme is data, not code. Put source text in `data/sources/<id>/`, describe the form fields and rules in `data/schemes/<id>.json`, and add a few test forms. The full guide is in [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md#scheme-packs).

## Contribute

We would love help, especially from **Marathi speakers**, **accessibility testers** and anyone who has watched a relative struggle with a government form.

- Browse the [good first issues](https://github.com/Aarya-Mhatre69/seva-sakhi-unified/labels/good%20first%20issue) and [help wanted](https://github.com/Aarya-Mhatre69/seva-sakhi-unified/labels/help%20wanted).
- Read [CONTRIBUTING.md](CONTRIBUTING.md) (setup, tests, how to open a pull request).
- Never include real citizens' data or secret keys in an issue or pull request.

## Project map

```
app/            FastAPI app: speech, schemes, dialogue, NLU, grievance, Kagad Vachak
data/schemes/   scheme packs (form fields + rules)      data/sources/   scheme text
static/         the web pages (no build step)           tests/          pytest suite
tools/          key check · document ingest · WER and SUS scoring
docs/           developer guide · recording kit · Marathi review sheet
```

## Credits

Built by [Aarya Mhatre](https://github.com/Aarya-Mhatre69) and [Allen](https://github.com/allen1407).
Licensed under the [MIT License](LICENSE).

<sub>Keywords: Marathi, मराठी, voice AI, speech to text, text to speech, ASR, TTS, Sarvam, Bhashini, Indic NLP, civic tech, GovTech, digital inclusion, accessibility, Maharashtra, Ladki Bahin, e-governance, grievance redressal, FastAPI, low literacy, Anganwadi.</sub>
