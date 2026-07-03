# ZZUMC Backend

Minimal FastAPI backend for the admin panel.

## Run

```sh
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

If the Python user site is not writable on Windows, install into the project:

```sh
python -m pip install --target .deps -r requirements.txt
set PYTHONPATH=.deps
python -m uvicorn app.main:app --reload
```

Default database is `sqlite:///./zzumc.db`. Override with:

```sh
ZZUMC_DATABASE_URL=postgresql+psycopg://user:pass@host/db python -m uvicorn app.main:app
```

Default seed accounts:

- `super@zzumc.com` / `admin123`
- `content@zzumc.com` / `content123`
- `observer@zzumc.com` / `observer123`

Skipped: Redis/Celery/review workflow; add them when sync jobs or traffic prove they need a queue.
