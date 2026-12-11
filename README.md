# 💍 Maharashtrian Wedding OS v2 — Streamlit + Supabase

A mobile-friendly starter for planning a 15 February 2027 Maharashtrian wedding.

## What is included

- **Refreshed look**: maroon & gold theme, countdown hero banner, card-style metrics, navigation at the top of the sidebar, a consistent page header with a "Bride's side / Groom's side / Public" tag, a centred login screen, and a phone-friendly layout (2 metric cards per row)
- Wedding countdown and a "needs attention" dashboard (overdue tasks, tasks due this week, invites not sent, RSVPs pending, confirmed headcount, room double-bookings)
- Wedding functions with date, time/muhurat and venue, plus a one-tap **share schedule on WhatsApp**
- Master checklist with due dates, priorities, overdue badges and a one-click **suggested countdown checklist** (side-aware: Nauvari/mundavlya for the bride, safa for the groom)
- Guest directory with Bride/Groom/Common views, editable **RSVP**, **invite status**, event and pax (people), plus a **caterer & venue headcount** estimate
- **Guest types and outreach tracking**: a type per guest (groom's/bride's brother, family, friend, colleague…), 📞 Called and 💬 WhatsApp-sent checkbox columns, KPIs (called, WhatsApp'd, not reached, chase for reply, response rate, avg party size, no usable phone), a "Guests by type" breakdown, and quick-view filters
- WhatsApp broadcast centre with presets (invitation, RSVP reminder, venue & timings, thank you), safe `{name}` / `{event}` / `{date}` templating, and automatic +91 for 10-digit numbers
- **Room allocation** with hotel, room type, adults/children, check-in/out and double-booking warnings
- Budget and payments, with a **Dues & Alerts** tab: what is still owed to each vendor, over/near-budget warnings per category, and spend per expected guest
- Vendors, with a printable **Contact Sheet** (WhatsApp links, .txt / .csv download, copy-as-WhatsApp)
- **Task owners**: the checklist "Assigned to" field is editable (e.g. Dad, Mama, Priya), with a Tasks-by-owner view, reassign form and a per-person to-do list you can send on WhatsApp
- **Daily digest** on Home: overdue and upcoming tasks, next functions, pending vendor balances and RSVPs, ready to paste/send on WhatsApp
- Jewellery
- Bride/Groom grooming
- Rituals and Guruji
- Tent, decoration, transport, parking, gifts, emergency kit
- Photography events and shot-list notes
- **Backup & Settings** page: Excel backup download, database health check and passkey check
- Supabase backend (no SQLite)

## 1. Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Create / update the Supabase schema

Create a project at https://supabase.com/

Open SQL Editor and run:

`database/schema.sql`

The script is **idempotent**: it is safe to run again on an existing project and will add any columns newer app versions need (RSVP, invite status, room details, event time, etc.) without touching your data. After pulling an update, run it once more. The **Backup & Settings** page shows whether anything is still missing.

## 3. Configure local secrets

Create `.streamlit/secrets.toml`:

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_ANON_KEY"

# Family passkeys. Change these! If omitted, the insecure defaults bride123 / groom123 are used.
[access]
bride = "choose-a-strong-passkey"
groom = "choose-another-passkey"
```

Use the public/anon key for this starter. Do not commit secrets.

## 4. Run

```bash
streamlit run app.py
```

Open:

http://localhost:8501

## 5. Phone testing

Find your Mac IP:

```bash
ipconfig getifaddr en0
```

Run:

```bash
streamlit run app.py --server.address=0.0.0.0
```

On your phone, while on the same Wi-Fi:

`http://YOUR_MAC_IP:8501`

## 6. Deploy to Streamlit Community Cloud

1. Push this project to a private GitHub repository.
2. Open Streamlit Community Cloud.
3. Create a new app and select the repository.
4. Main file: `app.py`.
5. Add the following secrets in the app's Secrets settings (including your own passkeys):

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_ANON_KEY"

[access]
bride = "choose-a-strong-passkey"
groom = "choose-another-passkey"
```

6. Deploy.

## Tests

Pure-logic helpers (dates, WhatsApp numbers, countdown checklist, room conflicts, export) live in `services/helpers.py`:

```bash
python -m unittest discover -s tests -t .
```

## Important

This is a clean v2 starter, not the final production build. Before inviting parents/guests, add Supabase Auth and Row Level Security (RLS). The current schema is designed for the couple's shared wedding workspace and is intentionally simple. Access is gated by the family passkeys above, so always set your own.

## Excel

Use **Backup & Settings → Prepare backup** for an Excel copy of your data at any time. Supabase is the live source of truth.

`tools/import_excel_to_db.py` is an old, incomplete importer whose sheet mapping does not match the current tables. Do not run it against your live project.
