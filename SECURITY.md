# Production security review — NamazTimes 1.0.0

Reviewed 6 December 2026, against the code as shipped. Run
`python scripts/smoke_test.py` to re-check the live behaviour after any
change.

## What was checked

### Secrets

- **No secret is committed.** The Flask secret key comes from the
  `NAMAZTIMES_SECRET_KEY` environment variable. The code only falls back
  to a fixed development key when the variable is not set, and that
  fallback must never be used in production — set the variable before
  deploying. Checked with `git grep` for `SECRET_KEY`, `password`,
  `token`, `api_key`: only the environment lookup and the dev fallback
  appear.
- No `.env`, `.venv`, `__pycache__` or credentials are in the repository
  (`.gitignore` covers them). No binary files are committed.

### Sessions and cookies

- The settings cookie (`namaztimes_settings`) is `HttpOnly`, `SameSite=Lax`,
  and expires after one year. It holds only display settings (method, Asr
  school, minute adjustments, high-latitude method) — no personal data.
- The Flask session holds only the chosen city or custom coordinates.
- Sessions use a server-side signed cookie with the secret key above.

### Response headers

Set on every response in the app factory's `after_request` handler:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: SAMEORIGIN`
- `Referrer-Policy: no-referrer-when-downgrading`

Verified live by `scripts/smoke_test.py`.

### Input validation

- **City:** looked up in the known list by exact (case-insensitive) name;
  an unknown name falls back to Lahore. No user input reaches a query or
  a file path.
- **Custom location:** latitude must be between −90 and 90, longitude
  between −180 and 180, timezone between −12 and 14; anything else shows
  an error message and keeps the previous location.
- **Settings:** method, Asr school and high-latitude method are accepted
  only if they are in the known lists; anything else falls back to the
  defaults. Per-prayer minute adjustments are clamped to ±30 minutes.
- **Dates:** the API rejects unparseable dates with a 400 and a JSON
  error; the timetable rejects years outside 2000–2100 and months outside
  1–12 with a 400.
- **Coordinates on the Qibla endpoint:** missing or unparseable values
  return a 400.
- Jinja auto-escapes every value shown on a page, so a crafted city name
  cannot inject markup.

### Dependencies

- Flask 3.x only, plus pytest for tests. The prayer math, Hijri converter
  and Qibla calculator are pure Python standard library, so there is no
  third-party code in the calculation path. The only CDN asset is
  Bootstrap CSS/JS, loaded with the standard integrity-checked links.

### What the app does not do

- No database, no user accounts, no uploads, no file writes at runtime.
- No data leaves the server: times are computed in-process; the app calls
  no external service at runtime.
- No logging of request data.

## Deploying

- Run with a production WSGI server (for example `gunicorn`), never with
  `app.run(debug=True)` — `run.py` is for local development only.
- Set `NAMAZTIMES_SECRET_KEY` to a long random value first.
- Serve behind HTTPS so the settings cookie and session cannot be read on
  the wire; the `SameSite=Lax` cookie flag already protects against
  cross-site form posts.
- The app is stateless, so it can run behind any number of workers.

## Open items

- The development fallback secret key is convenient for local work but
  would be a real risk if anyone deployed without the environment
  variable. Consider making production start-up fail loudly when
  `NAMAZTIMES_SECRET_KEY` is not set (a future change; the smoke test
  already checks the headers, and the README tells the deployer to set it).
- No rate limiting is configured. The calculation is cheap (pure
  arithmetic, no I/O), so abuse would cost CPU only; add a reverse-proxy
  rate limit if the API is exposed publicly.
