# Run Proofline

## Fastest path — everything on one port (what the deployed service does)

```bash
bash scripts/production.sh      # builds the UI, serves UI + API on :8200
```

Open http://localhost:8200. No signup needed: click **Open demo workspace**.

## Development (hot reload)

```bash
pip install -r backend/requirements.txt
cd frontend && npm ci && cd ..
bash start.sh                   # API :8000, web :3000
```

## Tests

```bash
python -m pytest tests -q       # 89 tests
python scripts/smoke.py http://127.0.0.1:8200   # end-to-end journey against a live URL
```

## Configuration

Copy `.env.example` to `.env` and fill in Supabase keys for hosted accounts.
Without them the demo workspace, local dev accounts and rule-based reviews still
work — only hosted signup is unavailable, and the API says so explicitly.
See `docs/DEPLOYMENT.md` for the full variable table and hosting steps.
