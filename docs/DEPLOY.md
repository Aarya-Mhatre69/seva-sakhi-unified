# Running and deploying Seva Sakhi

## Docker (recommended)

```bash
docker compose up --build
```

Open <http://localhost:8000>. No keys are needed: without `SARVAM_API_KEY` the app
runs in mock mode (typed text in, text out).

To use the real speech and analysis providers, copy `.env.example` to `.env`,
fill in the keys, set `MOCK_MODE=0`, and run the same command again. `.env` is
git-ignored: never commit it.

`docker compose` keeps the SQLite database and logs in named volumes
(`seva-data`, `seva-logs`), so they survive `docker compose down`/`up`
(use `down -v` to delete them).

### Postgres instead of SQLite

1. In `.env`, add `DATABASE_URL=postgresql://seva:seva@db:5432/seva`
   (change the password in `docker-compose.yml` before exposing it).
2. Run `docker compose --profile postgres up --build`.

Grievances store their audio in the database (only with the citizen's consent),
so Postgres also makes recordings durable.

### Plain docker

```bash
docker build -t seva-sakhi .
docker run --rm -p 8000:8000 seva-sakhi
```

## Deploy to a free host: Render

[Render](https://render.com) runs Docker web services on a free instance
(750 free hours per workspace per month; the service sleeps after 15 minutes
without traffic and wakes on the next request).

1. Push your fork to GitHub.
2. In Render: **New → Web Service**, connect the repository, and choose the
   **Docker** runtime. Render builds the `Dockerfile`.
3. Set `TRUST_FORWARDED_FOR=1`, so rate limits count each visitor and not Render's proxy.
   Then add the same variables as `.env` under **Environment** (or use
   **Secret Files** for `.env`). Render sets `PORT` itself; the image listens on it.
4. Choose the **Free** instance type and deploy.

Free instances have an **ephemeral disk**: the SQLite file, logs and anything
else written inside the container disappear on redeploy or restart. For
anything you care about, set `DATABASE_URL` to a Postgres database (Render
Postgres, Supabase, Neon and others have free tiers) or store recordings in
object storage. For a demo, keep `MOCK_MODE=1` and let the data be temporary.

## Without Docker

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows;  source .venv/bin/activate on Linux/macOS
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
