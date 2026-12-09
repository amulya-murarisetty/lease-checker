# LeaseLens: public website (MAI105 Responsible AI project)

## Dashboard:
https://lease-checker.onrender.com/

Plain-language Ontario tenant rules, each linked to the official page. Ask a question, check a lease, check a rent-increase date.
Information only, not legal advice.

## Run it on your laptop
    python -m venv .venv && .venv\Scripts\activate      (Mac/Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    python server.py                                    -> http://127.0.0.1:5000
    python -m pytest -q                                 -> 57 tests should pass

## Deploy it (example: Render, free tier)
1. Put this folder in a GitHub repo. 2. Render > New > Web Service > pick the repo.
3. Build command `pip install -r requirements.txt`, start command `gunicorn server:app --workers 2 --timeout 60`.
4. Environment variables: `SECRET_KEY` (long random text), `ADMIN_PASSWORD`, `LEASE_ENGINE=offline`, `TRUST_PROXY=1`, `SECURE_COOKIES=1`.
5. Open `/healthz` (should say ok), then test /ask, /lease, /rent, /admin.
Notes: Ollama cannot run on a free host, so the live site uses the built-in rules engine (the one we measured). Free disks are often wiped on restart, so reported answers can be lost: for real use set `LEASE_DATA_DIR` to a persistent disk.

## Where things are
- `rules.py` the 11 rule notes. `links.py` official links per rule (and how we confirmed each). `components.py` what every part of the site is and why (shown on the site; `python make_components_doc.py` writes docs/COMPONENTS.md).
- `server.py` the website. `templates/`, `static/` pages, design, small JS.
- `harness.py`, `harness_qa.py`, `harness_llm.py` the tests and measurements (unchanged). `tests/` 57 tests.

## Before you submit
Verify every rule note against the official pages (links on each rule page). N10 (discrimination) is marked "not yet confirmed" on the site until you do. Re-check the Board's phone and email. Write your own predictions before any run.
