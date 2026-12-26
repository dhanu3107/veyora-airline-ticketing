# Veyora Backend (FastAPI)

REST API for **Veyora Airline Ticketing** - an academic / portfolio prototype.
Flight data is built-in demo data or the Duffel **test** environment. **No real tickets are sold and no payments are taken.**

## Run it (macOS / Linux)

```bash
cd "/Users/dhananjinuwanthika/Documents/Veyora Software/veyora-backend"

python3 -m venv .venv                      # once
source .venv/bin/activate
pip install -r requirements-dev.txt        # once (runtime + test tools)

cp .env.example .env                       # once, then edit .env (see below)
python -c "import secrets; print(secrets.token_urlsafe(48))"   # copy the output into JWT_SECRET_KEY

uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000/docs** to try every endpoint.
The server refuses to start (with a clear message) while a secret is missing, too weak, or still a `REPLACE_` placeholder.

### Minimum `.env`
```
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<your strong password>
JWT_SECRET_KEY=<the random value generated above>
```
Everything else has a safe default (demo flights, local SQLite file `veyora_v2.db`, CORS for `http://localhost:3000`).

### Try the admin endpoints in /docs
1. Click **Authorize** (top right), enter your `ADMIN_USERNAME` / `ADMIN_PASSWORD`, click Authorize.
2. Now `GET /api/v1/admin/bookings`, `PATCH .../issue` and `PUT /api/v1/admin/settings` work.

### Try a booking end to end (curl)
```bash
# 1. search - copy an "offer_token" from the result
curl "http://localhost:8000/api/v1/flights/search?origin=MUC&destination=CMB&departure_date=2027-02-01&adults=1&baggage_filter=STUDENT"

# 2. create the booking request with that token
curl -X POST http://localhost:8000/api/v1/bookings -H "Content-Type: application/json" -d '{
  "offer_token": "PASTE_TOKEN", "passenger_name": "Test Passenger", "email": "test@example.com",
  "whatsapp": "+49 000 0000099", "dsgvo_consent": true }'
```

### Run the tests
```bash
pytest
```

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/v1/health` | none | Liveness + database check |
| GET | `/api/v1/flights/search` | none | `origin`, `destination`, `departure_date`, `adults` (1-6), `baggage_filter` (`ALL`/`STUDENT`) |
| POST | `/api/v1/bookings` | none | Create a booking request. Needs `dsgvo_consent: true`. Returns `VYT-XXXX` + demo payment block |
| POST | `/api/v1/admin/login` | none | Form fields `username`, `password` -> JWT (60 min) |
| POST | `/api/v1/bookings/track` | none | Status by `reference_code`; PNR only with matching `last_name` |
| GET | `/api/v1/admin/bookings` | JWT | List requests (`status`, `limit`, `offset`) |
| PATCH | `/api/v1/admin/bookings/{id}/verify-payment` | JWT | Mark the demo SEPA payment verified |
| PATCH | `/api/v1/admin/bookings/{id}/issue` | JWT | After verification: generate a 6-character **demo** PNR |
| GET | `/api/v1/admin/settings` | JWT | Read markup + data mode |
| PUT | `/api/v1/admin/settings` | JWT | Update markup (`flat` EUR up to 500 / `percent` up to 100) and data mode (`DEMO_PORTFOLIO` / `DUFFEL_SANDBOX`) |

Errors always look like `{"error": {"code": "...", "message": "...", "fields": [...]}}`.

## How the code is organised

```
app/
  main.py                 app factory, CORS, security headers, router registration
  core/                   config.py (settings), security.py (JWT), errors.py, rate_limit.py
  api/deps.py             dependency injection (session -> repository -> service)
  api/v1/routes/          flights.py, bookings.py, admin.py, health.py (thin HTTP layer)
  services/               duffel_service.py, demo_catalogue.py, route_generator.py, pricing_service.py, offer_token.py (business rules)
  repositories/           booking_repo.py (all database queries)
  models/orm.py           SQLAlchemy tables      db/  engine, sessions, first-run seed data
  schemas/                flight_schema.py (every request/response model)
tests/                    76 automated tests
```
Routes -> services -> repositories -> database. No layer imports "upwards", and nothing imports Streamlit.

## Design notes
- **Price integrity:** every search result carries an encrypted, signed `offer_token`. A booking is priced only from that token (30 min lifetime) - never from a price sent by the client. The wholesale price is inside the encrypted token, so customers cannot see your margin.
- **Reference codes:** `VYT-<1000 + row id>`, assigned inside the same transaction as the insert, so two simultaneous bookings can never share a code.
- **Privacy:** only name, e-mail, WhatsApp number and flight details are stored. No passport number, date of birth or card data. Logs contain booking references, never personal data.
- **Payments:** the booking response contains a clearly labelled demo block with **no bank account fields**.
- **Duffel:** sandbox only. Keys starting with `duffel_live_` are rejected at start-up. The service only searches; it never creates orders.
- **Database:** SQLite by default. Set `DATABASE_URL=postgresql://...` (e.g. Supabase) to use PostgreSQL - the same code runs on both. With `APP_ENV=production` the server refuses to start without `DATABASE_URL`.
- **Demo data:** the two seeded bookings (`VYT-1001`, `VYT-1002`) use obviously fake people and `@example.com` addresses.

## Known limitations (prototype)
- The login lockout and booking rate limit are in-memory, so they reset on restart and are per server process.
- Sample fares work for any pair of real IATA codes: hand-written for Germany <-> Colombo, otherwise generated from distance.
- The PostgreSQL path was run against a local PostgreSQL 18 server, not yet against Supabase.
- There is no customer account system and no self-service deletion of a booking.
