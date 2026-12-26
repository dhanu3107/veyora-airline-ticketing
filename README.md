# Veyora Airline Ticketing

Veyora is a full-stack flight search and booking-request prototype built for international students, expats, and first-time travelers. Powered by a decoupled **Next.js (TypeScript)** frontend and a **FastAPI (Python)** backend, it focuses on transparent upfront pricing, clear 35–40 kg checked baggage allowances, multi-language support (`EN` / `DE` / `SI`), and a data-minimal booking flow (DSGVO Art. 6(1)(b)).

> **Note:** Academic portfolio project built for demonstration purposes. All routes and fares shown in demo mode are sample data; no real tickets are issued and no live payments are processed.


A multilingual flight search and booking-request web app for international students, overseas workers,
expats and first-time travellers. Airport search covers the whole world (135 airports listed, any IATA
code can be typed).

## Academic prototype and compliance notice
This is a **portfolio / research prototype, not a live business**.
- Schedules and fares are **sample data** (or the Duffel **test** environment). No ticket is issued by any
  airline and the PNR shown after staff approval is a made-up demo code.
- **No payments are taken.** Payment screens show placeholder text only, no IBAN, BIC or account number.
- **Data minimisation (EU DSGVO / GDPR Art. 6(1)(b)):** only the lead passenger's name, email, WhatsApp number
  and the chosen flight are stored. No passport numbers, no card data.
- Visa, residence-permit and work-permit questions (for example § 16b AufenthG for students in Germany) are
  **out of scope**: the app gives no immigration or legal advice, and this notice is not legal advice either.
- The "student baggage" indicator only looks at the ending of an email address. Nobody is contacted or verified.

## What it does
- English, German and Sinhala (German and Sinhala wording still needs a native-speaker review)
- One-way and round-trip search, filters for stops, airline and 35 kg+ baggage
- Flight numbers, local times, layover durations and one all-inclusive price
  (wholesale price and margin are visible to staff only)
- Booking request with consent and a `VYT-XXXX` reference; public self-service status tracker
  (Requested, Payment verified, PNR issued)
- Staff dashboard: verify the demo bank transfer, issue a demo PNR, change the markup live, see wholesale price and margin

## Project folders
```text
Veyora Software/
├── veyora-backend/          FastAPI REST API: routes, services, repositories, tests, Dockerfile
│   ├── app/                 application code
│   ├── tests/               pytest suite
│   └── .env                 local settings and staff login (git-ignored, never share)
├── veyora-web/              Next.js + TypeScript website
│   ├── src/                 pages, components, translations (src/lib/i18n.ts)
│   └── .env.local           local settings (git-ignored)
├── _old_streamlit_backup/   retired Streamlit prototype and its root files (git-ignored, not used)
├── start-demo.sh            starts API and website together
├── render.yaml              Render deployment blueprint
├── CLAUDE.md                project rules
└── README.md
```
`venv/` and `.venv/` at this level are empty Python environments left from the Streamlit prototype (they contain
only `pip`). Nothing uses them, so `venv/` can be deleted after the demo. The project's real environment is `veyora-backend/.venv`.

## Architecture
```mermaid
flowchart LR
  B[Browser] --> W["Presentation tier<br/>Next.js + TypeScript"]
  W -->|"REST (JSON)"| A["Application tier<br/>FastAPI REST API + JWT auth"]
  A --> D[("Data tier<br/>SQLite locally / PostgreSQL")]
  A --> M["Dynamic markup engine"]
  A --> F["Flight data adapter<br/>sample fares or Duffel (test mode)"]
```

| Layer | Stack |
|---|---|
| Frontend | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS 4, lucide-react |
| Backend | FastAPI, Pydantic 2, SQLAlchemy 2; routes, services, repositories |
| Data | SQLite for development, PostgreSQL in production |

## Run locally
Needs Python 3.11+ and Node.js 20.9+. The settings files `veyora-backend/.env` and `veyora-web/.env.local`
already exist on this machine (copy `.env.example` in each folder to create them elsewhere).

**Easiest:** open Terminal and run
```bash
cd "$HOME/Documents/Veyora Software"
./start-demo.sh
```
Then open http://localhost:3000. Stop with `Ctrl+C`. The first start builds the website once.

**Or two terminals** (same result; the second one shows live code changes):
```bash
# Terminal 1: API on http://localhost:8000 (interactive docs at /docs)
cd "$HOME/Documents/Veyora Software/veyora-backend"
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```
```bash
# Terminal 2: website on http://localhost:3000
cd "$HOME/Documents/Veyora Software/veyora-web"
npm run dev
```

Staff area: http://localhost:3000/admin/login. The login is `ADMIN_USERNAME` and `ADMIN_PASSWORD` in `veyora-backend/.env`.
A fresh database is created and seeded automatically with two fake bookings (`VYT-1001`, `VYT-1002`).
To reset the demo, stop the servers and move `veyora-backend/veyora_v2.db` somewhere else.

First-time setup on a new machine:
```bash
cd veyora-backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements-dev.txt
cp .env.example .env     # then set ADMIN_PASSWORD and JWT_SECRET_KEY (python -c "import secrets; print(secrets.token_urlsafe(48))")
cd ../veyora-web && npm install && cp .env.example .env.local
```
Checks: `pytest` in `veyora-backend/`; `npm run lint`, `npm run typecheck`, `npm run build` in `veyora-web/`.

## Key API endpoints
| Method | Path (under `/api/v1`) | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | none | Liveness and database check |
| GET | `/flights/search` | none | Search offers |
| POST | `/bookings` | none | Create a booking request |
| POST | `/bookings/track` | none | Status by reference; PNR also needs the surname |
| POST | `/admin/login` | none | Get a JWT |
| GET | `/admin/bookings` | JWT | List requests |
| PATCH | `/admin/bookings/{id}/verify-payment` | JWT | Mark the demo payment verified |
| PATCH | `/admin/bookings/{id}/issue` | JWT | Issue a demo PNR (only after verification) |
| GET, PUT | `/admin/settings` | JWT | Markup and data source |

## Flight data modes
- **Sample fares** (default): works for any pair of real airport codes, no key needed.
- **Duffel test environment**: set `DUFFEL_API_TOKEN` to a `duffel_test_` key and switch in the staff
  dashboard. Test offers come from a fictional airline and report no baggage weight. Live keys are refused.

## Deploy
Order matters: database, then API, then website.

### 1. Database: Supabase
1. Create a project in an EU region.
2. **Connect** → copy the **Session pooler** connection string and insert your database password
   (URL-encode special characters such as `@`, `#`, `/`).

### 2. API: Render
1. Push this folder to its own GitHub repository (see "Before you push").
2. Render → **New** → **Blueprint** → pick the repository (`render.yaml` is used).
3. Enter the values it asks for:

| Variable | Value |
|---|---|
| `DATABASE_URL` | the Supabase string |
| `ADMIN_USERNAME` | your choice |
| `ADMIN_PASSWORD` | a long, unique password (at least 8 characters, 16+ recommended) |
| `ALLOWED_ORIGINS` | your Vercel URL (set after step 3, no trailing slash) |
| `DUFFEL_API_TOKEN` | leave empty, or a `duffel_test_` key |

`JWT_SECRET_KEY` is generated by Render.

4. **Required:** after the first successful start, run this in the Supabase SQL editor. Without it,
   Supabase's public REST API can expose the booking table. The backend is unaffected.
```sql
alter table booking_requests enable row level security;
alter table app_settings enable row level security;
```

### 3. Website: Vercel
1. **Add New Project** → import the repository → set **Root Directory** to `veyora-web`.
2. Add both variables, with your Render URL as the value:
   `NEXT_PUBLIC_API_URL` and `BACKEND_URL` (e.g. `https://veyora-api.onrender.com`).
3. Deploy, then put the Vercel URL into `ALLOWED_ORIGINS` on Render.

### Before you push
Create the repository **inside this folder**, then check what will be committed:
```bash
cd "path/to/Veyora Software"
git init
git add .
git status        # no .env, *.db, node_modules or backup folders should be listed
```
Use your GitHub `noreply` address as the commit email if you do not want your address public.

## Security and privacy
- Prices come from an encrypted server-issued offer token, never from the browser.
- The admin JWT is kept in an `httpOnly`, `SameSite=Strict` cookie; page scripts cannot read it.
- Only name, email, WhatsApp number and flight details are stored. No passport numbers or card data.
- Keys starting with `duffel_live_` are rejected at start-up.

## Known limitations
- Sample fares are invented. Germany to Colombo uses hand-written schedules; all other pairs are
  generated from airport distance (airlines and hubs are real, times and prices are not). Economy only.
  A round trip is two one-way fares, so the staff markup applies to each direction.
- One lead passenger per request, even for several adults. No emails or WhatsApp messages are sent.
- Rate limits are in memory. Behind a hosting proxy all visitors share one limit
  (10 bookings and 20 status checks per minute).
- Free tiers sleep when idle, so the first request after a pause is slow.
- The privacy notice is a prototype text, not legal advice. A real service would need an imprint,
  a reviewed privacy policy, a deletion process and a proper payment and ticketing provider.

  
## Team & Collaboration

Veyora was built collaboratively end-to-end as a 2-person academic portfolio prototype (sample fares only; no real tickets or live payments are processed). Both contributors worked together on product decisions, architecture discussions, and testing, with primary ownership areas below:

- **Dhananji Wanigawitharana (@dhanu3107) — Project Lead & Backend / API Developer**
  - Designed and managed the decoupled FastAPI backend (`veyora-backend`) and REST API endpoints for flight search (`GET /api/v1/flights/search`), booking requests (`POST /api/v1/bookings`), and staff operations (`/api/v1/admin/*`)
  - Configured environment-based API key management and secret hygiene (`.env`, `.env.example`, `.gitignore`, `pydantic-settings` config, `DUFFEL_API_TOKEN` handling)
  - Implemented switching logic between `DEMO_PORTFOLIO` mode and `DUFFEL_SANDBOX` mode, including the startup safety guard that rejects `duffel_live_` keys
  - Worked on JWT authentication (`OAuth2PasswordBearer`) for protected admin routes, Pydantic validation (including required `dsgvo_consent`), dynamic markup settings, and database configuration (local SQLite `veyora_v2.db` with optional PostgreSQL via `DATABASE_URL`)
  - Coordinated project documentation (`README.md`) and end-to-end flow verification

- **Sadeepa (@sadee22) — Supporting Collaborator (Frontend, Review & Testing)**
  - Supported the Next.js (`veyora-web`) frontend interface, Espresso Brown & Cream design system, responsive layouts, and multi-language (`EN` / `DE` / `SI`) user experience
  - Assisted with architecture and code review across backend/frontend integration, hub-and-spoke routing logic, and fare display checks (keeping wholesale pricing hidden from customer views)
  - Conducted security/secret-leak verification before publishing, cross-machine macOS setup troubleshooting, automated test checks, and deployment configuration review (`render.yaml`, `start-demo.sh`)
