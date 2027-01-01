import streamlit as st
from datetime import date, datetime, timedelta
import pandas as pd
from services.supabase_client import get_client, is_configured
from services.helpers import (
    parse_date, whatsapp_number, render_template, task_bucket, sort_tasks_by_due,
    is_done, starter_tasks, first_value, find_room_conflicts, schedule_share_text,
    tables_to_excel_bytes, to_int, vendor_balances, budget_health, tasks_by_owner,
    owner_task_text, daily_digest_text, vendor_contact_rows, contact_sheet_text,
    GUEST_TYPES, to_bool, guess_guest_type, guest_reached, guest_outreach_stats, guest_type_breakdown,
    is_http_url, with_attachment, guests_to_vcf, human_size, MEDIA_TYPES,
)
from services.calendar_view import render_calendar
from services.task_filters import render_task_filters
from services.extras import render_attire, render_lifafa, render_event_brief
from services.media import upload_media, list_media, MAX_UPLOAD_MB, media_extensions
import html as _html
import hmac
import re
import urllib.parse

# Helper function for phone number validation
def validate_phone_number(phone_str):
    """Validates that the phone number contains only digits, spaces, hyphens, or plus signs, 
    and has a reasonable length (e.g., 10 digits for standard mobile numbers)."""
    if not phone_str:
        return True # Optional/empty check handled separately if required
    # Strip spaces and common symbols to check digit count
    digits_only = re.sub(r'\D', '', phone_str)
    # Check if length is appropriate (e.g., 10 digits for local, up to 12-13 with country code)
    if len(digits_only) < 10 or len(digits_only) > 15:
        return False
    return True

# Helper function for Indian Numbering System (Lakhs, Crores)
def number_to_indian_words(num):
    """Converts a number into words using the Indian numbering system (Lakhs, Crores)."""
    if num is None or num == 0:
        return "Zero rupees"
    
    try:
        num = float(num)
    except (ValueError, TypeError):
        return ""

    if num < 0:
        return "Minus " + number_to_indian_words(abs(num))

    # Convert to integer for formatting if it's a whole number, otherwise keep decimal
    if num.is_integer():
        n = int(num)
    else:
        n = round(num, 2)

    def helper(n):
        if n == 0:
            return ""
        elif n < 20:
            words = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
                     "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
            return words[n]
        elif n < 100:
            tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
            return tens[n // 10] + (" " + helper(n % 10) if n % 10 != 0 else "")
        elif n < 1000:
            return helper(n // 100) + " Hundred" + (" and " + helper(n % 100) if n % 100 != 0 else "")
        elif n < 100000:
            return helper(n // 1000) + " Thousand" + (" " + helper(n % 1000) if n % 1000 != 0 else "")
        elif n < 10000000:
            return helper(n // 100000) + " Lakh" + (" " + helper(n % 100000) if n % 100000 != 0 else "")
        else:
            return helper(n // 10000000) + " Crore" + (" " + helper(n % 10000000) if n % 10000000 != 0 else "")

    result = helper(n)
    return f"{result.strip()} Rupees Only"

# =========================================================
# MONEY INPUT WITH AMOUNT IN WORDS
# =========================================================

def money_input_with_words(
    container,
    label,
    value=0.0,
    min_value=0.0,
    step=1000.0,
    key=None,
    help_text=None,
):
    """
    Reusable money input component.

    Shows:
    1. Numeric amount input
    2. Amount converted to Indian Rupees in words

    Example:
    ₹1,25,000
    One Lakh Twenty Five Thousand Rupees Only
    """

    amount = container.number_input(
        label,
        min_value=min_value,
        step=step,
        value=value,
        key=key,
        help=help_text,
    )

    amount = float(amount)

    if amount > 0:

        words = number_to_indian_words(amount)

        container.markdown(
            f"""
            <div style="
                margin-top: -8px;
                margin-bottom: 12px;
                padding: 8px 12px;
                border-radius: 8px;
                background-color: rgba(49, 51, 63, 0.08);
                border-left: 4px solid #4CAF50;
                font-size: 14px;
                line-height: 1.5;
            ">
                💬 <strong>In Words:</strong><br>
                {words}
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        container.caption(
            "💬 In Words: Zero Rupees Only"
        )

    return amount

from services.data import (
    list_rows,
    insert_row as _insert_row,
    update_row as _update_row,
    delete_row as _delete_row,
    count_rows,
    wedding_date, wedding_name
)

# ---------- Read-only guard (public view cannot write) ----------
def _blocked_write():
    st.warning("🔒 This is a read-only public view. Log in with your family passkey to make changes.")
    return None

def insert_row(*args, **kwargs):
    if st.session_state.get("read_only"):
        return _blocked_write()
    return _insert_row(*args, **kwargs)

def update_row(*args, **kwargs):
    if st.session_state.get("read_only"):
        return _blocked_write()
    return _update_row(*args, **kwargs)

def delete_row(*args, **kwargs):
    if st.session_state.get("read_only"):
        return _blocked_write()
    return _delete_row(*args, **kwargs)

st.set_page_config(
    page_title="Our Wedding",
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme ----------
st.markdown("""
<style>
:root {
    --ivory:#fbf7f0; --maroon:#7b263a; --maroon-dark:#5a1b2b; --saffron:#d9822b;
    --green:#4d6b57; --gold:#b28a3b; --gold-soft:#f3d9a4; --line:#eadfce; --ink:#3b2f2f; --muted:#6b625a;
}
.stApp { background: var(--ivory); }
.block-container { padding-top: 4.2rem; padding-bottom: 4rem; max-width: 1180px; }

/* Headings: warm serif for a wedding-invitation feel */
h1, h2, h3, .hero h1, .page-head h1, .brand-title {
    font-family: Georgia, 'Times New Roman', serif !important; letter-spacing: -.01em; color: var(--maroon);
}
h2 { font-size: 1.55rem !important; }
h3 { font-size: 1.25rem !important; }
hr { border: 0 !important; height: 1px !important; margin: 1.6rem 0 !important;
     background: linear-gradient(90deg, transparent, var(--gold), transparent) !important; opacity: .55; }

/* Hide Streamlit chrome that isn't useful for family members */
[data-testid="stAppDeployButton"], .stDeployButton, footer { display: none !important; }

/* Sidebar */
[data-testid="stSidebar"] { background: linear-gradient(180deg,#f7eddf,#f1e3cf); border-right: 1px solid var(--line); }
[data-testid="stSidebarUserContent"] { padding-top: .6rem; }
.brand { display:flex; align-items:center; gap:.7rem; padding:.2rem .2rem .9rem; }
.brand-ring { font-size:1.9rem; line-height:1; }
.brand-title { font-size:1.2rem; font-weight:700; line-height:1.15; }
.brand-sub { font-size:.8rem; color: var(--muted); margin-top:.1rem; }
.who { display:flex; align-items:center; gap:.6rem; padding:.7rem .85rem; border-radius:14px;
       background:#fff; border:1px solid var(--line); margin:.3rem 0 .6rem; }
.who .dot { width:.6rem; height:.6rem; border-radius:50%; background: var(--green); flex:none; }
.who.public .dot { background: var(--saffron); }
.who b { color: var(--ink); font-size:.95rem; }
.who small { display:block; color: var(--muted); font-size:.75rem; line-height:1.25; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:.2rem; }
[data-testid="stSidebar"] [role="radiogroup"] label { width:100%; padding:.5rem .8rem; border-radius:12px; cursor:pointer;
    transition: background .15s ease; }
[data-testid="stSidebar"] [role="radiogroup"] label:not([data-selected="true"]):hover { background: rgba(123,38,58,.08); }
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div > div:first-child { display:none; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-size:.98rem; font-weight:500; }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] { background: var(--maroon); box-shadow: 0 4px 12px rgba(123,38,58,.25); }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p { color:#fff !important; font-weight:600; }

/* Hero banner (Home + login) */
.hero {
    position:relative; overflow:hidden; display:flex; align-items:center; justify-content:space-between; gap:1.5rem;
    padding: 1.6rem 1.8rem; border-radius: 22px; margin-bottom: 1.2rem; color:#fdf3e3;
    background:
        radial-gradient(circle at 92% 12%, rgba(243,217,164,.28), transparent 38%),
        linear-gradient(135deg, var(--maroon) 0%, var(--maroon-dark) 100%);
    border: 1px solid var(--gold); box-shadow: 0 10px 28px rgba(90,27,43,.22);
}
.hero::before { content:""; position:absolute; inset:0 0 auto 0; height:5px;
    background: repeating-linear-gradient(90deg, var(--gold) 0 14px, var(--saffron) 14px 28px); }
.hero h1 { color:#fff !important; font-size:2rem; margin:.15rem 0 .35rem; line-height:1.15; padding:0; }
.hero .eyebrow { display:inline-block; font-size:.75rem; letter-spacing:.08em; text-transform:uppercase;
    padding:.18rem .65rem; border-radius:999px; background:rgba(255,255,255,.14); border:1px solid rgba(243,217,164,.5); }
.hero .hero-date { font-size:1.05rem; color: var(--gold-soft); font-weight:600; }
.hero .small { color:#f2dfc6; font-size:.92rem; margin-top:.35rem; }
.countdown { text-align:center; min-width:150px; padding:.9rem 1.1rem; border-radius:18px;
    background:rgba(255,255,255,.1); border:1px solid rgba(243,217,164,.55); }
.countdown .num { font-family: Georgia, serif; font-size:3.4rem; font-weight:700; line-height:1; color: var(--gold-soft); }
.countdown .lbl { font-size:.8rem; letter-spacing:.1em; text-transform:uppercase; margin-top:.25rem; }
.countdown .weeks { font-size:.78rem; color:#f2dfc6; margin-top:.15rem; }

/* Page header */
.page-head { display:flex; align-items:flex-end; justify-content:space-between; gap:1rem; flex-wrap:wrap;
    padding-bottom:.9rem; margin-bottom:1rem; border-bottom:2px solid var(--gold); position:relative; }
.page-head h1 { font-size:1.9rem; margin:0; padding:0; line-height:1.15; }
.page-head p { margin:.25rem 0 0; color: var(--muted); font-size:.95rem; }
.pill { display:inline-block; padding:.22rem .8rem; border-radius:999px; font-size:.78rem; font-weight:600;
    color: var(--maroon); background:#f6e7e9; border:1px solid #e6c6cc; white-space:nowrap; }
.section-label { font-size:.78rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color: var(--gold); margin:1.1rem 0 .4rem; }

/* Metric cards */
[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-top:3px solid var(--gold);
    border-radius:14px; padding:.8rem 1rem .7rem; box-shadow:0 3px 12px rgba(70,40,20,.05); min-height:7.2rem;
    container-type:inline-size; }
[data-testid="stMetricLabel"] p { font-size:.82rem; color: var(--muted); font-weight:600; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { overflow:visible !important; text-overflow:clip !important; white-space:normal !important; }
[data-testid="stMetricValue"] { font-family: Georgia, serif; color: var(--maroon); }
/* Value text shrinks with its card (cqw) so long rupee amounts never get cut or wrapped */
[data-testid="stMetricValue"] p { font-size:1.3rem; font-size:clamp(1rem, 14cqw, 1.7rem); font-weight:700; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { overflow:visible !important; text-overflow:clip !important; white-space:nowrap !important; }

/* Cards, forms, expanders, alerts, tables */
.card { padding:1rem; border-radius:18px; background:#fff; border:1px solid var(--line); box-shadow:0 4px 18px rgba(70,40,20,.05); }
.small { color: var(--muted); font-size:.9rem; }
[data-testid="stForm"] { background:#fff; border:1px solid var(--line); border-radius:16px; padding:1.1rem 1.2rem; box-shadow:0 3px 12px rgba(70,40,20,.04); }
[data-testid="stExpander"] { background:#fff; border:1px solid var(--line) !important; border-radius:14px; overflow:hidden; }
[data-testid="stExpander"] summary { font-weight:600; }
[data-testid="stAlert"] { border-radius:14px; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
[data-testid="stProgress"] [role="progressbar"] > div { background: linear-gradient(90deg, var(--saffron), var(--maroon)); }

/* Tabs (div[role=tab] on current Streamlit, button[role=tab] on older releases) */
[role="tablist"] { gap:.4rem !important; border-bottom:1px solid var(--line); }
[role="tab"] { padding:.6rem 1rem !important; border-radius:10px 10px 0 0; }
[role="tab"] p { font-weight:600; font-size:.95rem; }
[role="tab"][aria-selected="true"] { background: rgba(123,38,58,.07); }
[role="tab"][aria-selected="true"] p { color: var(--maroon); }

/* Buttons & inputs */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button,
[data-testid="stLinkButton"] a { border-radius:10px; font-weight:600; transition: transform .1s ease, box-shadow .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover,
[data-testid="stLinkButton"] a:hover { transform: translateY(-1px); box-shadow:0 4px 12px rgba(123,38,58,.18); }

/* Phones */
@media (max-width: 640px) {
    .block-container { padding: 3.6rem .85rem 3rem; }
    .hero { flex-direction:column; align-items:flex-start; padding:1.3rem 1.1rem; gap:1rem; }
    .hero h1 { font-size:1.55rem; }
    .countdown { width:100%; display:flex; align-items:baseline; justify-content:center; gap:.6rem; padding:.7rem; }
    .countdown .num { font-size:2.4rem; }
    .countdown .weeks { display:none; }
    .page-head h1 { font-size:1.5rem; }
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] [data-testid="stMetric"]) { flex-wrap:wrap; gap:.6rem; }
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] [data-testid="stMetric"]) > [data-testid="stColumn"] { min-width:calc(50% - .4rem) !important; flex:1 1 calc(50% - .4rem) !important; }
    [data-testid="stMetricValue"] p { font-size:1.35rem; font-size:clamp(1rem, 14cqw, 1.5rem); }
    [data-testid="stMetric"] { padding:.6rem .75rem; min-height:6rem; }
}
</style>
""", unsafe_allow_html=True)

# ---------- Config & Sidebar Profile Switcher ----------
if "wedding_id" not in st.session_state:
    st.session_state.wedding_id = "default-wedding"

wd = wedding_date()
raw_days_left = (wd - date.today()).days
days_left = max(raw_days_left, 0)
name = wedding_name()

if raw_days_left > 1:
    countdown_text = f"{raw_days_left} days to go"
elif raw_days_left == 1:
    countdown_text = "1 day to go"
elif raw_days_left == 0:
    countdown_text = "Today is the day! 🎉"
else:
    countdown_text = "Congratulations! 🎉"


def hero_html(eyebrow, title, subtitle=""):
    """Maroon banner with the live countdown, shared by the login screen and Home."""
    if raw_days_left > 0:
        weeks, rem = divmod(raw_days_left, 7)
        num, lbl = str(raw_days_left), "day to go" if raw_days_left == 1 else "days to go"
        extra = f"{weeks} wk {rem} d" if weeks else ""
    else:
        num, lbl, extra = ("🎉", "Today!", "") if raw_days_left == 0 else ("🎊", "Married!", "")
    return f"""
    <div class="hero">
      <div>
        <span class="eyebrow">{_html.escape(eyebrow)}</span>
        <h1>{_html.escape(title)}</h1>
        <div class="hero-date">📅 {wd.strftime('%A, %d %B %Y')}</div>
        <div class="small">{_html.escape(subtitle)}</div>
      </div>
      <div class="countdown"><div class="num">{num}</div><div class="lbl">{lbl}</div><div class="weeks">{extra}</div></div>
    </div>
    """


st.sidebar.markdown(f"""
<div class="brand">
  <div class="brand-ring">💍</div>
  <div><div class="brand-title">Wedding Planner</div>
  <div class="brand-sub">{wd.strftime('%d %b %Y')} · {countdown_text}</div></div>
</div>
""", unsafe_allow_html=True)
# Reserve the nav spot right under the brand; the radio is filled in once access is known.
nav_slot = st.sidebar.container()

st.sidebar.markdown("---")

# ---------- Access Control (per-side passkey login) ----------
def _access_passkeys():
    """Passkeys per side. Override in .streamlit/secrets.toml under [access]."""
    defaults = {"bride": "bride123", "groom": "groom123"}
    try:
        cfg = dict(st.secrets.get("access", {}))
    except Exception:
        cfg = {}
    return {
        "bride": cfg.get("bride", defaults["bride"]),
        "groom": cfg.get("groom", defaults["groom"]),
    }

def _using_default_passkeys():
    return bool({"bride123", "groom123"} & set(_access_passkeys().values()))

if "auth_side" not in st.session_state:
    st.session_state.auth_side = None  # None | 'bride' | 'groom' | 'public'

# Gate the whole app: nothing renders until either a valid passkey is entered
# or the visitor chooses the public (read-only info) view.
if st.session_state.auth_side is None:
    # No sidebar on the login screen — there's nothing to navigate to yet.
    st.markdown("<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'], "
                "[data-testid='stExpandSidebarButton'] { display: none !important; }</style>",
                unsafe_allow_html=True)
    _, login_col, _ = st.columns([1, 2.2, 1])
    with login_col:
        st.markdown(hero_html("Family planner", name,
                              "Enter your family passkey for full details, or browse the public info."),
                    unsafe_allow_html=True)
        with st.form("login_form"):
            entered = st.text_input("Passkey", type="password", placeholder="Enter your passkey")
            submitted = st.form_submit_button("Enter →", type="primary")
        st.caption("The bride's family and the groom's family each have their own passkey. "
                   "You'll only see your own side's private details (budget, guests, personal prep).")
        if submitted:
            matched = next((side for side, key in _access_passkeys().items()
                            if entered and hmac.compare_digest(entered.encode(), str(key).encode())), None)
            if matched:
                st.session_state.auth_side = matched
                st.rerun()
            else:
                st.error("Incorrect passkey. Please check with your family coordinator and try again.")

        st.markdown("---")
        st.caption("Just here to help or attend? You can browse the shareable info (schedule, "
                   "rituals, logistics, venue & vendor contacts) without a passkey — read-only.")
        if st.button("👀 Continue without login (view public info)"):
            st.session_state.auth_side = "public"
            st.rerun()
    st.stop()

# ---- Determine access mode ----
IS_PUBLIC = st.session_state.auth_side == "public"
st.session_state.read_only = IS_PUBLIC

if IS_PUBLIC:
    # Public visitors see shareable, combined info only — no side-private data, read-only.
    st.session_state.selected_side = "both"
    selected_profile = "Guest"
    st.sidebar.markdown("""
    <div class="who public"><span class="dot"></span>
      <div><b>Public view</b><small>Read-only · shareable info only. Log in with a passkey for full details.</small></div>
    </div>
    """, unsafe_allow_html=True)
    if st.sidebar.button("🔑 Log in with passkey"):
        st.session_state.auth_side = None
        st.rerun()
else:
    # Authenticated: lock the view to the logged-in side (no free switching).
    st.session_state.selected_side = st.session_state.auth_side
    selected_profile = st.session_state.auth_side.capitalize()
    st.sidebar.markdown(f"""
    <div class="who"><span class="dot"></span>
      <div><b>{selected_profile}'s family</b><small>Full access · your side's details only</small></div>
    </div>
    """, unsafe_allow_html=True)
    if _using_default_passkeys():
        st.sidebar.warning("⚠️ Default passkeys are in use. Set your own under `[access]` in Secrets "
                           "before sharing the link.")
    if st.sidebar.button("🔓 Log out"):
        st.session_state.auth_side = None
        st.rerun()

_PUBLIC_PAGES = ["📅 Plan", "📞 Vendors", "🪔 Rituals", "🎪 Logistics", "📋 Info, Stays & Memories"]
_ALL_PAGES = ["🏠 Home", "📅 Plan", "👥 People", "💰 Money", "📞 Vendors",
              "💍 Personal Prep", "🪔 Rituals", "🎪 Logistics", "📋 Info, Stays & Memories",
              "⚙️ Backup & Settings"]
page = nav_slot.radio("Navigate", _PUBLIC_PAGES if IS_PUBLIC else _ALL_PAGES, label_visibility="collapsed")


def page_header(title, subtitle=""):
    """Consistent page banner: title, one-line purpose, and which side's data is shown."""
    who = "Public · read-only" if IS_PUBLIC else f"{selected_profile}'s side"
    st.markdown(f"""
    <div class="page-head">
      <div><h1>{title}</h1><p>{subtitle}</p></div>
      <span class="pill">{who}</span>
    </div>
    """, unsafe_allow_html=True)

# ---- Read-only UI: disable all edit widgets in public mode ----
# Patch once per session; wrappers check read_only dynamically so logging in
# re-enables everything. Sidebar buttons (st.sidebar.button) are untouched.
if not st.session_state.get("_ro_patched"):
    _orig_button = st.button
    _orig_form_submit = st.form_submit_button
    _orig_data_editor = st.data_editor

    def _ro_button(*a, **k):
        if st.session_state.get("read_only"):
            k["disabled"] = True
        return _orig_button(*a, **k)

    def _ro_form_submit(*a, **k):
        if st.session_state.get("read_only"):
            k["disabled"] = True
        return _orig_form_submit(*a, **k)

    def _ro_data_editor(*a, **k):
        if st.session_state.get("read_only"):
            k["disabled"] = True
        return _orig_data_editor(*a, **k)

    st.button = _ro_button
    st.form_submit_button = _ro_form_submit
    st.data_editor = _ro_data_editor
    st.session_state["_ro_patched"] = True

if IS_PUBLIC:
    st.info("🔒 **Public read-only view** — you can browse the info, but adding, editing, "
            "and saving are disabled. Log in with a family passkey to make changes.")

if not is_configured():
    st.warning("Supabase is not configured yet. The app UI is available, but database operations are disabled. Follow README.md to configure it.")

def safe_count(table):
    try:
        return count_rows(table, st.session_state.wedding_id)
    except Exception:
        return 0

def safe_rows(table, limit=500):
    """list_rows that shows a friendly error instead of crashing the page."""
    if not is_configured():
        return []
    try:
        return list_rows(table, st.session_state.wedding_id, limit=limit)
    except Exception as err:
        st.error(f"Could not load `{table}`: {err}")
        return []

@st.cache_data(ttl=60, show_spinner=False)
def _columns_available(table, columns):
    try:
        get_client().table(table).select(",".join(columns)).limit(1).execute()
        return True
    except Exception:
        return False

def has_columns(table, *columns):
    """True if the live DB has these columns (i.e. database/schema.sql was run)."""
    return is_configured() and _columns_available(table, tuple(columns))

EVENT_OPTIONS = ["Shaadi + Reception", "Shaadi", "Reception"]
RSVP_OPTIONS = ["Pending", "Yes", "Maybe", "No"]
INVITE_OPTIONS = ["Not Sent", "Sent", "Card Delivered"]
GUEST_TYPE_OPTIONS = GUEST_TYPES
GUEST_TYPE_HELP = ("Immediate Family = parents, siblings, grandparents • Relative = uncles, aunts, cousins • "
                   "Family Friend = friends of your parents • Friend = your own friends")

def filter_by_side(rows):
    """Helper to filter rows based on session profile state."""
    if not rows:
        return []
    side_mode = st.session_state.get("selected_side", "bride")
    if side_mode == "both":
        return rows
    
    filtered = []
    for r in rows:
        r_side = str(r.get("side") or "").strip().lower()
        if not r_side or r_side == side_mode or r_side in ["common", "shared", "both"]:
            filtered.append(r)
    return filtered

def function_name_col():
    """Older databases store the function name in `function_event` instead of `name`."""
    return "name" if has_columns("wedding_functions", "name") or not has_columns("wedding_functions", "function_event") else "function_event"

def function_rows():
    """Wedding functions for the active side, each with a normalised `name`."""
    return [{**f, "name": str(first_value(f, "name", "function_event", default="") or "")}
            for f in filter_by_side(safe_rows("wedding_functions", 100))]

# ---------- Home ----------
if page == "🏠 Home":
    st.markdown(hero_html(f"{selected_profile}'s view" if not IS_PUBLIC else "Guest view", name,
                          "Your wedding command centre — everything in one place."),
                unsafe_allow_html=True)

    # 1. High-Level Metrics Overview
    filtered_tasks = filter_by_side(safe_rows("tasks", 300))
    filtered_guests = filter_by_side(safe_rows("guests", 1000))
    filtered_vendors = filter_by_side(safe_rows("vendors", 200))
    filtered_funcs = filter_by_side(safe_rows("wedding_functions", 100))

    completed_tasks = sum(1 for t in filtered_tasks if is_done(t))
    total_tasks = len(filtered_tasks)
    total_pax = sum(to_int(g.get("pax"), 1) for g in filtered_guests)
    yes_pax = sum(to_int(g.get("pax"), 1) for g in filtered_guests if str(g.get("rsvp") or "").lower() == "yes")
    rsvp_pending = sum(1 for g in filtered_guests if str(g.get("rsvp") or "pending").lower() == "pending")

    st.markdown('<div class="section-label">At a glance</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 Task Progress", f"{completed_tasks} / {total_tasks}", delta=f"{int((completed_tasks/total_tasks)*100) if total_tasks > 0 else 0}% Done")
    c2.metric("👥 RSVP Confirmed (people)", f"{yes_pax} / {total_pax}", delta=f"{rsvp_pending} awaiting reply", delta_color="off")
    c3.metric("📞 Booked Vendors", len(filtered_vendors))
    c4.metric("💒 Total Functions", len(filtered_funcs))

    # Needs-attention strip: what to act on today
    open_tasks = [t for t in filtered_tasks if t.get("title") and not is_done(t)]
    overdue_tasks = [t for t in open_tasks if task_bucket(t) == "overdue"]
    week_tasks = [t for t in open_tasks if task_bucket(t) == "this_week"]
    invite_tracking = has_columns("guests", "invite_status")
    invites_pending = sum(1 for g in filtered_guests if str(g.get("invite_status") or "Not Sent").lower() == "not sent")

    st.markdown('<div class="section-label">Needs attention</div>', unsafe_allow_html=True)
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("⏰ Overdue Tasks", len(overdue_tasks), delta="act now" if overdue_tasks else "all clear", delta_color="inverse" if overdue_tasks else "off")
    a2.metric("📆 Due in Next 7 Days", len(week_tasks))
    a3.metric("✉️ Invites Not Sent", invites_pending if invite_tracking else "—",
              help=None if invite_tracking else "Run database/schema.sql in Supabase to enable invite tracking.")
    a4.metric("🙋 RSVP Pending (entries)", rsvp_pending)

    room_conflicts = find_room_conflicts(filter_by_side(safe_rows("rooms", 500)))
    if room_conflicts:
        st.warning(f"🏨 {len(room_conflicts)} room double-booking(s) detected. Open **People → Room Allocations** to fix.")

    payment_rows = filter_by_side(safe_rows("payments", 1000))
    vendor_dues = vendor_balances(filtered_vendors, payment_rows)
    vendors_owed = [b for b in vendor_dues if b["status"] == "Balance due"]
    total_owed = sum(b["balance"] for b in vendors_owed)

    st.markdown("---")

    # 2. Split Layout: Actionable Items & Today's Schedule/Roadmap
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.subheader("🚨 Priority Action Items")
        if filtered_tasks:
            valid_pending_tasks = sort_tasks_by_due(open_tasks)

            if valid_pending_tasks:
                for t in valid_pending_tasks[:5]:
                    with st.container(border=True):
                        t_col1, t_col2 = st.columns([3, 1])
                        flag = "🔴 " if task_bucket(t) == "overdue" else ("🟠 " if task_bucket(t) == "this_week" else "📌 ")
                        t_col1.markdown(f"**{flag}{t.get('title')}**")
                        t_col1.caption(f"Due: {str(t.get('due_date') or 'TBD')[:10]} • Owner: {t.get('owner') or 'N/A'} • Priority: {t.get('priority') or 'Medium'}")

                        # Quick status toggle directly on home page
                        if t_col2.button("✅ Done", key=f"home_done_{t.get('id')}"):
                            if is_configured():
                                update_row("tasks", t["id"], {"status": "Done"})
                                st.rerun()
                if len(valid_pending_tasks) > 5:
                    st.caption(f"+ {len(valid_pending_tasks) - 5} more open tasks in **Plan → Master Checklist**.")
            else:
                st.success("All tasks for this profile are completed! 🎉")
        else:
            st.info("No tasks logged yet. Head to Plan to add some — or load the suggested countdown checklist there.")

    with col_right:
        st.subheader("📍 Upcoming Functions Roadmap")
        if filtered_funcs:
            today_d = date.today()
            named_funcs = [f for f in filtered_funcs if first_value(f, "name", "function_event", default=None)]
            upcoming_funcs = [f for f in named_funcs
                              if (parse_date(first_value(f, "event_date", "planned_date", default=None)) or date.max) >= today_d]
            sorted_funcs = sorted(upcoming_funcs, key=lambda x: parse_date(first_value(x, "event_date", "planned_date", default=None)) or date.max)
            if sorted_funcs:
                for f in sorted_funcs[:3]:
                    f_date = parse_date(first_value(f, "event_date", "planned_date", default=None))
                    until = f" • in {(f_date - today_d).days} day(s)" if f_date else ""
                    time_txt = first_value(f, "event_time", "time", default="")
                    with st.container(border=True):
                        st.markdown(f"**🪔 {first_value(f, 'name', 'function_event')}**")
                        st.caption(f"📅 {f_date.isoformat() if f_date else 'TBD'}{(' ' + str(time_txt)) if time_txt else ''}{until} | 📍 {first_value(f, 'venue', 'location', default='TBD')}")
            elif named_funcs:
                st.success("All scheduled functions are done. 🎉")
            else:
                st.info("No active functions found.")
        else:
            st.info("No wedding functions scheduled yet.")

        st.markdown("### 💰 Budget Snapshot")
        budgets_list = filter_by_side(safe_rows("budgets", 200))
        if budgets_list:
            df_b = pd.DataFrame(budgets_list)
            tot_p = float(pd.to_numeric(df_b["planned"], errors="coerce").fillna(0).sum()) if "planned" in df_b.columns else 0.0
            tot_a = float(pd.to_numeric(df_b["actual"], errors="coerce").fillna(0).sum()) if "actual" in df_b.columns else 0.0
            st.progress(min(tot_a / tot_p if tot_p > 0 else 0.0, 1.0), text=f"Spent ₹{tot_a:,.0f} of ₹{tot_p:,.0f} Planned")
            budget_watch = [h for h in budget_health(budgets_list, payment_rows) if h["status"] in ("over", "near", "no_budget")]
            if budget_watch:
                flags = {"over": "🔴 over", "near": "🟠 nearly used", "no_budget": "⚪ no budget set"}
                st.warning("📊 Budget watch: " + " • ".join(f"{h['category']} ({flags[h['status']]})" for h in budget_watch[:4]))
        else:
            st.caption("No budget tracking data added yet.")
        if vendors_owed:
            st.caption(f"💳 Still owed to vendors: **₹{total_owed:,.0f}** across {len(vendors_owed)} vendor(s) — see **Money → Dues & Alerts**.")

    st.markdown("---")
    with st.expander("📣 Daily digest — copy or share with the family group"):
        st.caption("A short summary of what needs attention today. Paste it into the family WhatsApp group.")
        digest_text = daily_digest_text(name, wd, filtered_tasks, filtered_funcs, vendor_dues, rsvp_pending)
        st.code(digest_text, language=None)
        st.link_button("💬 Share on WhatsApp", f"https://wa.me/?text={urllib.parse.quote(digest_text)}")
# ---------- Plan ----------
elif page == "📅 Plan":
    page_header("📅 Plan", "Wedding functions, schedule and the master checklist")
    plan_tab_names = ["Wedding Functions", "Master Checklist", "🗓️ Sequence"] + ([] if IS_PUBLIC else ["🎯 Event Brief"])
    _plan_tabs = st.tabs(plan_tab_names)
    tab1, tab2 = _plan_tabs[0], _plan_tabs[1]
    with _plan_tabs[2]:
        if IS_PUBLIC:
            render_calendar(functions=function_rows(), tasks=[], payments=[], wedding_day=wd)
        else:
            render_calendar(
                functions=function_rows(),
                tasks=filter_by_side(safe_rows("tasks", 1000)),
                payments=filter_by_side(safe_rows("payments", 1000)),
                cues=filter_by_side(safe_rows("event_cues", 2000)),
                wedding_day=wd,
            )
    if not IS_PUBLIC:
        with _plan_tabs[3]:
            render_event_brief(
                functions=function_rows(),
                attire_loader=lambda: filter_by_side(list_rows("attire", st.session_state.wedding_id, limit=2000)),
                cues_loader=lambda: filter_by_side(list_rows("event_cues", st.session_state.wedding_id, limit=2000)),
                insert_row=insert_row, update_row=update_row, delete_row=delete_row, is_configured=is_configured,
                side=st.session_state.get("selected_side", "both"), wedding_id=st.session_state.wedding_id,
            )

    with tab1:
        st.markdown("""
        <div style="padding: 1rem; border-radius: 14px; background: linear-gradient(135deg, #fff2e6, #ffe6d5); border: 1px solid #ffd1b3; margin-bottom: 1rem;">
            <h3 style="color: #994d00; margin-top: 0;">🎉 Wedding Functions Master Command Center</h3>
            <p style="margin-bottom: 0; color: #663300;">Customize your chronological timeline, shift sequence orders instantly, adjust budgets, schedule multiple family Kelvan dinners, and manage side allocations interactively.</p>
        </div>
        """, unsafe_allow_html=True)
        
        funcs = filter_by_side(list_rows("wedding_functions", st.session_state.wedding_id, limit=100))
        
        if funcs:
            df_funcs = pd.DataFrame(funcs)
            
            # Clean and properly convert sort_order to numeric
            if "sort_order" not in df_funcs.columns or df_funcs["sort_order"].isna().all():
                df_funcs["sort_order"] = 0
            else:
                df_funcs["sort_order"] = pd.to_numeric(df_funcs["sort_order"], errors="coerce").fillna(0).astype(int)

            if "event_date" not in df_funcs.columns:
                df_funcs["event_date"] = None

            # Sort the dataframe ascending by sort_order
            df_funcs = df_funcs.sort_values(by="sort_order", ascending=True, na_position="last").reset_index(drop=True)

            col1, col2, col3 = st.columns(3)
            col1.metric("✨ Total Functions", len(df_funcs))
            if "guests_est" in df_funcs.columns and df_funcs["guests_est"].notna().any():
                col2.metric("👥 Max Est. Guests", f"{df_funcs['guests_est'].max():,.0f}")
            else:
                col2.metric("👥 Max Est. Guests", "0")
            
            if IS_PUBLIC:
                col3.metric("💰 Total Functions Budget", "🔒 Login to view")
            elif "budget_inr" in df_funcs.columns:
                total_func_budget = df_funcs['budget_inr'].fillna(0).sum()
                col3.metric("💰 Total Functions Budget", f"₹{total_func_budget:,.0f}")
            else:
                col3.metric("💰 Total Functions Budget", "₹0")
                
            st.markdown("---")
            
            with st.container():
                st.markdown("### 🗺️ Chronological Schedule & Sequence Control")
                st.caption("Change the 'Sequence' number (e.g., 1, 2, 3...) and click 'Save Updates' to instantly re-order your timeline.")
                
                for index, f in df_funcs.iterrows():
                    func_name = str(f.get('name', f.get('function_event', 'Function')))
                    is_kelvan = "kelvan" in func_name.lower()
                    
                    with st.container(border=True):
                        head_col1, head_col2, head_col3 = st.columns([3, 1, 1])
                        with head_col1:
                            current_seq = int(f.get('sort_order', 0) or 0)
                            st.markdown(f"#### 🪔 {func_name} &nbsp; <span style='font-size:0.8rem; background:#ffe6d5; color:#994d00; padding:2px 8px; border-radius:10px;'>Seq: {current_seq}</span>", unsafe_allow_html=True)
                        with head_col2:
                            new_order = st.number_input("Sequence", value=current_seq, step=1, key=f"order_{f.get('id')}")
                        with head_col3:
                            curr_side = f.get('side', 'common')
                            side_options = ["bride", "groom", "common"]
                            side_index = side_options.index(curr_side) if curr_side in side_options else 2
                            new_side = st.selectbox("Side", side_options, index=side_index, key=f"side_select_{f.get('id')}")

                        mah_context = f.get('typical_maharashtrian_context', f.get('notes', 'Traditional Maharashtrian Ceremony'))
                        notes_info = f.get('notes', '')
                        
                        if is_kelvan:
                            st.markdown(f"> **🍲 Kelvan Planner Summary:** Multi-family hosted dinners. **Active Schedule / Families:** {notes_info if notes_info else 'None scheduled yet'}")
                        else:
                            st.markdown(f"> **Cultural Context:** {mah_context}")

                        if is_kelvan:
                            # Kelvan only requires family list / scheduler matrix and basic controls (Sequence, Side, Save/Delete)
                            st.markdown("##### 🍽️ Kelvan Family Scheduler Matrix")
                            existing_notes_raw = str(f.get('notes', ''))
                            parsed_entries = [e.strip() for e in existing_notes_raw.split(";") if e.strip()] if existing_notes_raw else []
                            
                            kc1, kc2, kc3 = st.columns([1.5, 1, 1.5])
                            family_input = kc1.text_input("Family Name", placeholder="e.g., Joshi Family", key=f"k_fam_{f.get('id')}")
                            family_date = kc2.date_input("Hosting Date", value=wd, key=f"k_date_{f.get('id')}")
                            family_loc = kc3.text_input("Hosting Location", placeholder="e.g., Baner Residence", key=f"k_loc_{f.get('id')}")
                            
                            if st.button("➕ Add Family Schedule", key=f"add_k_fam_{f.get('id')}"):
                                if family_input:
                                    loc_str = f" @ {family_loc}" if family_loc else ""
                                    new_entry_str = f"{family_input} ({family_date.strftime('%d %b')}{loc_str})"
                                    parsed_entries.append(new_entry_str)
                                    updated_notes_str = "; ".join(parsed_entries)
                                    
                                    if is_configured():
                                        update_row("wedding_functions", f["id"], {"notes": updated_notes_str})
                                        st.success(f"Added {family_input} to Kelvan schedule!")
                                        st.rerun()
                            
                            if parsed_entries:
                                st.caption("Current Scheduled Families:")
                                for idx_e, entry in enumerate(parsed_entries):
                                    ec1, ec2 = st.columns([4, 1])
                                    ec1.text(f"• {entry}")
                                    if ec2.button("❌", key=f"del_entry_{f.get('id')}_{idx_e}"):
                                        parsed_entries.pop(idx_e)
                                        updated_notes_str = "; ".join(parsed_entries)
                                        if is_configured():
                                            update_row("wedding_functions", f["id"], {"notes": updated_notes_str})
                                            st.rerun()
                                            
                            new_notes = "; ".join(parsed_entries)
                            
                            act_col1, act_col2, _ = st.columns([1, 1, 2])
                            with act_col1:
                                if st.button("💾 Save Updates", key=f"save_func_{f.get('id')}"):
                                    if is_configured():
                                        update_payload = {
                                            "side": new_side,
                                            "sort_order": int(new_order),
                                            "notes": new_notes
                                        }
                                        update_row("wedding_functions", f["id"], update_payload)
                                        if f"order_{f.get('id')}" in st.session_state:
                                            del st.session_state[f"order_{f.get('id')}"]
                                        st.success("Kelvan schedule saved!")
                                        st.rerun()
                            with act_col2:
                                if st.button("🗑️ Delete Event", key=f"delete_func_{f.get('id')}"):
                                    if is_configured():
                                        delete_row("wedding_functions", f["id"])
                                        st.warning("Function removed from roadmap.")
                                        st.rerun()
                        else:
                            det_col1, det_col2 = st.columns(2)
                            with det_col1:
                                curr_date = f.get('event_date', f.get('planned_date'))
                                try:
                                    parsed_date = date.fromisoformat(str(curr_date)[:10]) if curr_date else wd
                                except ValueError:
                                    parsed_date = wd
                                new_date = st.date_input("Event Date", value=parsed_date, key=f"date_{f.get('id')}")
                                new_venue = st.text_input("Venue / Location", value=str(first_value(f, 'venue', 'location', default='')), key=f"venue_{f.get('id')}")
                                time_tracked = has_columns("wedding_functions", "event_time")
                                if time_tracked:
                                    new_time = st.text_input("Time / Muhurat", value=str(first_value(f, "event_time", default="")), placeholder="e.g., 10:30 AM (Muhurat 11:42 AM)", key=f"time_{f.get('id')}")
                            with det_col2:
                                new_notes = f.get('typical_maharashtrian_context', f.get('notes', ''))
                                new_guests = st.number_input("Estimated Guests", min_value=0, value=max(0, to_int(f.get('guests_est'))), step=10, key=f"guests_{f.get('id')}")
                                if IS_PUBLIC:
                                    new_budget = float(to_int(f.get('budget_inr')))
                                    st.text_input("Allocated Budget", value="🔒 Login to view", disabled=True, key=f"budget_{f.get('id')}")
                                else:
                                    new_budget = st.number_input("Allocated Budget (₹)", min_value=0.0, value=max(0.0, float(to_int(f.get('budget_inr')))), step=5000.0, key=f"budget_{f.get('id')}")
                                
                            act_col1, act_col2, _ = st.columns([1, 1, 2])
                            with act_col1:
                                if st.button("💾 Save Updates", key=f"save_func_{f.get('id')}"):
                                    if is_configured():
                                        update_payload = {
                                            "event_date": new_date.isoformat(),
                                            "venue": new_venue,
                                            "guests_est": new_guests,
                                            "budget_inr": new_budget,
                                            "side": new_side,
                                            "sort_order": int(new_order)
                                        }
                                        if time_tracked:
                                            update_payload["event_time"] = new_time
                                        update_row("wedding_functions", f["id"], update_payload)
                                        if f"order_{f.get('id')}" in st.session_state:
                                            del st.session_state[f"order_{f.get('id')}"]
                                        st.success("Sequence and details saved!")
                                        st.rerun()
                            with act_col2:
                                if st.button("🗑️ Delete Event", key=f"delete_func_{f.get('id')}"):
                                    if is_configured():
                                        delete_row("wedding_functions", f["id"])
                                        st.warning("Function removed from roadmap.")
                                        st.rerun()
                            
        else:
            st.info("No wedding functions added yet. Use the form below to create your first event!")

        if funcs:
            with st.expander("📤 Share schedule (WhatsApp / copy)"):
                st.caption("A clean text version of the schedule — paste it into the family WhatsApp group.")
                share_text = schedule_share_text(name, wd, funcs)
                st.code(share_text, language=None)
                st.link_button("💬 Share on WhatsApp", f"https://wa.me/?text={urllib.parse.quote(share_text)}")

        st.markdown("---")
        with st.expander("➕ Add New Wedding Function"):
            with st.form("function_form"):
                a, b = st.columns(2)
                fname = a.text_input("Function Name", placeholder="e.g., Kelvan / Halad / Reception")
                fdate = b.date_input("Event Date", value=wd)
                
                c, d = st.columns(2)
                fvenue = c.text_input("Venue / Location Name")
                fnotes = d.text_input("Typical Maharashtrian Context", placeholder="e.g., Traditional pre-wedding family feast")
                time_tracked_add = has_columns("wedding_functions", "event_time")
                if time_tracked_add:
                    ftime = st.text_input("Time / Muhurat", placeholder="e.g., 10:30 AM (Muhurat 11:42 AM)")
                
                if st.form_submit_button("✨ Add Ceremony to Roadmap"):
                    if is_configured() and fname:
                        current_side_val = st.session_state.get("selected_side", "bride")
                        new_function = {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            function_name_col(): fname,
                            "event_date": fdate.isoformat(),
                            "venue": fvenue,
                            "notes": fnotes,
                        }
                        if has_columns("wedding_functions", "sort_order"):
                            new_function["sort_order"] = 0
                        if time_tracked_add:
                            new_function["event_time"] = ftime
                        try:
                            insert_row("wedding_functions", new_function)
                        except Exception as err:
                            st.error(f"Could not add the function: {getattr(err, 'message', None) or err}")
                            st.info("Run the latest `database/schema.sql` in the Supabase SQL Editor, then try again.")
                        else:
                            st.success("Function added successfully!")
                            st.rerun()

    with tab2:
        st.subheader("Master Checklist")
        
        # Enforce strict side mapping based on the active profile view header
        current_side_val = st.session_state.get("selected_side", "bride")
        locked_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
        
        # Display clear info banner indicating which side/profile view is currently active for new tasks
        side_display_name = locked_side.capitalize() if locked_side != "common" else "Both / Shared"
        st.info(f"📌 **Active Checklist Context:** New tasks added below will automatically be assigned to the **{side_display_name}** side.")

        # Completely lock the owner value based on active view side (fixed/disabled selection)
        if locked_side == "groom":
            fixed_owner = "Groom"
        elif locked_side == "bride":
            fixed_owner = "Bride"
        else:
            fixed_owner = "Couple"

        with st.form("task_form"):
            title = st.text_input("Task Description")
            x, y, z = st.columns(3)
            due = x.date_input("Due Date", value=date.today())
            priority = y.selectbox("Priority Level", ["Low", "Medium", "High", "Urgent"])
            
            # Defaults to the side's tag; type a person's name to assign the task to them
            owner = z.text_input("Assigned to", value=fixed_owner, help="Leave as is, or type who is responsible (e.g., Mama, Priya).")
            
            category_options = [
                "Invitations & Stationery", 
                "Venue & Catering", 
                "Decor & Florals", 
                "Attire & Jewelry", 
                "Photography & Videography", 
                "Rituals & Pandit Ji", 
                "Makeup & Grooming", 
                "Entertainment & Music", 
                "Gifts & Favors", 
                "Logistics & Transport", 
                "General / Other"
            ]
            category = st.selectbox("Category / Domain", category_options)

            if st.form_submit_button("➕ Add Task Item"):
                if is_configured() and title:
                    insert_row("tasks", {
                        "wedding_id": st.session_state.wedding_id, 
                        "side": locked_side,
                        "title": title,
                        "due_date": due.isoformat(), 
                        "priority": priority,
                        "owner": owner.strip() or fixed_owner, 
                        "category": category, 
                        "status": "Not Started"
                    })
                    st.success("Task added successfully.")
                    st.rerun()

        all_tasks = [t for t in filter_by_side(safe_rows("tasks", 500)) if t.get("title")]

        if not IS_PUBLIC:
            with st.expander("🌱 Load suggested countdown checklist (Maharashtrian wedding)"):
                st.caption("Adds ready-made tasks timed backwards from the wedding date — venue & muhurat, invitations, "
                           "attire, samagri, final headcount and more. Tasks already on your list are skipped, and "
                           "nothing is created already overdue.")
                existing_titles = {str(t.get("title")).strip().lower() for t in all_tasks}
                suggestions = [s for s in starter_tasks(wd, locked_side)
                               if s["title"].strip().lower() not in existing_titles]
                st.write(f"**{len(suggestions)}** suggested task(s) not yet on your list.")
                if st.button("➕ Add suggested tasks", key="load_starter_tasks", disabled=not suggestions):
                    if is_configured():
                        with st.spinner("Adding suggested tasks..."):
                            for s in suggestions:
                                insert_row("tasks", {
                                    "wedding_id": st.session_state.wedding_id,
                                    "side": locked_side,
                                    "owner": fixed_owner,
                                    "status": "Not Started",
                                    **s,
                                })
                        st.success(f"Added {len(suggestions)} tasks.")
                        st.rerun()

        if all_tasks:
            with st.expander("👤 Tasks by owner — who needs to do what"):
                owner_groups = tasks_by_owner(all_tasks)
                st.dataframe(
                    pd.DataFrame([{"Owner": g["owner"], "Open": len(g["open"]), "Overdue": g["overdue"], "Done": g["done"]}
                                  for g in owner_groups]),
                    use_container_width=True, hide_index=True,
                )
                owners_with_work = [g["owner"] for g in owner_groups if g["open"]]
                if owners_with_work:
                    picked_owner = st.selectbox("Show to-do list for", owners_with_work, key="owner_view_pick")
                    picked_group = next(g for g in owner_groups if g["owner"] == picked_owner)
                    owner_text = owner_task_text(picked_owner, picked_group["open"], name)
                    st.code(owner_text, language=None)
                    st.link_button(f"💬 Send {picked_owner}'s list on WhatsApp", f"https://wa.me/?text={urllib.parse.quote(owner_text)}")
                else:
                    st.success("Nothing pending for anyone. 🎉")

                open_for_assign = sort_tasks_by_due([t for t in all_tasks if not is_done(t)])
                if not IS_PUBLIC and open_for_assign:
                    st.markdown("###### 🔁 Reassign a task")
                    with st.form("reassign_task_form", clear_on_submit=True):
                        task_idx = st.selectbox(
                            "Task", range(len(open_for_assign)),
                            format_func=lambda i: f"{open_for_assign[i].get('title')} — now: {open_for_assign[i].get('owner') or 'Unassigned'}",
                        )
                        new_owner = st.text_input("New owner", placeholder="e.g., Mama, Priya, Dad")
                        if st.form_submit_button("👤 Reassign"):
                            if not new_owner.strip():
                                st.error("Please enter who should own this task.")
                            elif is_configured():
                                update_row("tasks", open_for_assign[task_idx]["id"], {"owner": new_owner.strip()})
                                st.success("Task reassigned.")
                                st.rerun()

            bucket_counts = {k: sum(1 for t in all_tasks if task_bucket(t) == k)
                             for k in ("overdue", "this_week", "upcoming", "no_date", "done")}
            st.caption(f"🔴 {bucket_counts['overdue']} overdue • 🟠 {bucket_counts['this_week']} due in 7 days • "
                       f"✅ {bucket_counts['done']} of {len(all_tasks)} done")
            task_view = st.radio("Show", ["Open", "Overdue", "Due in 7 days", "Done", "All"],
                                 horizontal=True, key="task_view")
            view_rules = {
                "Open": lambda t: task_bucket(t) != "done",
                "Overdue": lambda t: task_bucket(t) == "overdue",
                "Due in 7 days": lambda t: task_bucket(t) == "this_week",
                "Done": lambda t: task_bucket(t) == "done",
                "All": lambda t: True,
            }
            shown_tasks = render_task_filters([t for t in all_tasks if view_rules[task_view](t)], wedding_day=wd)
            if not shown_tasks:
                st.info("Nothing to show for this filter.")
            for t in shown_tasks:
                with st.container(border=True):
                    c1, c2, c3, c4 = st.columns([3, 2, 1.5, 0.8])
                    bucket = task_bucket(t)
                    flag = {"overdue": "🔴 ", "this_week": "🟠 ", "done": "✅ "}.get(bucket, "📌 ")
                    c1.markdown(f"**{flag}{t.get('title')}**")
                    c1.caption(f"Domain: {t.get('category') or 'General'} • Owner: {t.get('owner') or 'Unassigned'} • "
                               f"Side: {(t.get('side') or 'common').capitalize()} • Priority: {t.get('priority') or 'Medium'}")
                    c2.write(f"Due: {str(t.get('due_date') or 'TBD')[:10]}" + (" ⚠️ overdue" if bucket == "overdue" else ""))

                    status_options = ["Not Started", "In Progress", "Done"]
                    if is_done(t):
                        current_status = "Done"
                    else:
                        current_status = t.get("status") if t.get("status") in status_options else "Not Started"
                    new_status = c3.selectbox("Status", status_options, index=status_options.index(current_status),
                                              key=f"status_{t.get('id')}", disabled=IS_PUBLIC)
                    # Compare with what the widget showed (not the raw DB value) so merely viewing never rewrites data.
                    if not IS_PUBLIC and new_status != current_status and is_configured():
                        update_row("tasks", t["id"], {"status": new_status})
                        st.rerun()

                    with c4:
                        st.write("") # vertical spacing alignment
                        if st.button("🗑️", key=f"del_task_{t.get('id')}", help="Delete Task"):
                            if is_configured():
                                delete_row("tasks", t["id"])
                                st.warning("Task deleted.")
                                st.rerun()
        else:
            st.info("No checklist tasks found for this profile view.")
# ---------- People ----------
elif page == "👥 People":
    page_header("👥 People", "Guest list, RSVPs, invitations and room allocation")
    
    tab1, tab2, tab3, tab4, tab5, tab_lifafa = st.tabs([
        "📊 Guest Directory", 
        "🏨 Room Allocations", 
        "⚡ Quick Add",
        "🎙️ Step-by-Step Voice Assistant",
        "📁 Excel / CSV Upload",
        "🧧 Lifafa Khatabook"
    ])
    
    # 1. Fetch raw data reliably from Supabase (scoped to the logged-in side)
    raw_guests = filter_by_side(list_rows("guests", st.session_state.wedding_id, limit=1000))
    df_guests = pd.DataFrame(raw_guests) if raw_guests else pd.DataFrame()

    # 2. Resilient Schema Fallbacks
    required_columns = {
        "id": None,
        "name": "Unnamed Guest",
        "side": st.session_state.selected_side,
        "city": "",
        "phone": ""
    }

    for col, default_val in required_columns.items():
        if col not in df_guests.columns:
            df_guests[col] = default_val

    df_guests["name"] = df_guests["name"].astype(str)

    # Guest type + call/WhatsApp tracking need the newer DB columns (database/schema.sql)
    guest_cols_ready = has_columns("guests", "guest_type", "called", "whatsapp_sent")

    # --- TAB 1: Guest Directory & Insights ---
    with tab1:
        st.markdown("### 📊 Guest Directory & Insights")
        st.caption(f"Analyze guest demographics, review event participation, and manage your {selected_profile}-side roster.")
        
        if not df_guests.empty:
            # Normalise fields so metrics, filters and the editable grid all agree
            invite_tracked = has_columns("guests", "invite_status")
            for col, options, default in (
                ("event_type", EVENT_OPTIONS, "Shaadi + Reception"),
                ("rsvp", RSVP_OPTIONS, "Pending"),
                ("invite_status", INVITE_OPTIONS, "Not Sent"),
                ("guest_type", GUEST_TYPE_OPTIONS, "Not set"),
            ):
                if col not in df_guests.columns:
                    df_guests[col] = default
                lookup = {o.lower(): o for o in options}
                df_guests[col] = (df_guests[col].fillna("").astype(str).str.strip().str.lower()
                                  .map(lookup).fillna(default))
            for flag_col in ("called", "whatsapp_sent"):
                if flag_col not in df_guests.columns:
                    df_guests[flag_col] = False
                df_guests[flag_col] = [to_bool(v) for v in df_guests[flag_col]]
            if "pax" not in df_guests.columns:
                df_guests["pax"] = 1
            df_guests["pax"] = pd.to_numeric(df_guests["pax"], errors="coerce").fillna(1).astype(int)
            df_guests["city"] = df_guests["city"].fillna("").astype(str)
            df_guests["phone"] = df_guests["phone"].fillna("").astype(str)

            # --- INSIGHT METRICS & SUMMARY CARDS ---
            total_rows = len(df_guests)
            total_headcount = int(df_guests["pax"].sum())
            unique_cities = df_guests["city"].replace("", pd.NA).dropna().nunique()
            with_phones = df_guests["phone"].replace("", pd.NA).dropna().count()
            phone_completion_pct = int((with_phones / total_rows) * 100) if total_rows > 0 else 0

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("👥 Total Headcount", total_headcount, delta=f"{total_rows} entries ({selected_profile.capitalize()})")
            m2.metric("🏙️ Unique Cities", unique_cities, delta="Regions Covered" if unique_cities > 0 else None)
            m3.metric("📱 Contact Coverage", f"{phone_completion_pct}%", delta=f"{with_phones}/{total_rows} w/ Phone")
            m4.metric("🎉 Total Entries", total_rows)

            # RSVP summary (people, not entries)
            rsvp_pax = df_guests.groupby("rsvp")["pax"].sum()
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("✅ Attending (people)", int(rsvp_pax.get("Yes", 0)))
            r2.metric("⏳ Awaiting Reply", int(rsvp_pax.get("Pending", 0)))
            r3.metric("🤔 Maybe", int(rsvp_pax.get("Maybe", 0)))
            r4.metric("❌ Declined", int(rsvp_pax.get("No", 0)))

            # Outreach + guest-type KPIs (need the newer DB columns)
            if guest_cols_ready:
                guest_records = df_guests.to_dict("records")
                gstats = guest_outreach_stats(guest_records)
                type_rows = guest_type_breakdown(guest_records, GUEST_TYPE_OPTIONS)
                st.markdown('<div class="section-label">Outreach — who have we reached?</div>', unsafe_allow_html=True)
                o1, o2, o3, o4 = st.columns(4)
                o1.metric("📞 Called", f"{gstats['called']} / {gstats['entries']}",
                          delta=f"{gstats['called_pct']}% of entries", delta_color="off")
                o2.metric("💬 WhatsApp Sent", f"{gstats['whatsapp']} / {gstats['entries']}",
                          delta=f"{gstats['whatsapp_pct']}% of entries", delta_color="off")
                o3.metric("📭 Not Reached Yet", gstats["not_reached"], delta=f"{gstats['not_reached_people']} people", delta_color="off",
                          help="No call, no WhatsApp and invite not sent yet.")
                o4.metric("🔔 Chase for Reply", gstats["chase"], delta=f"{gstats['chase_people']} people", delta_color="off",
                          help="Already contacted (call / WhatsApp / invite) but RSVP is still Pending.")

                top_group = next((r for r in type_rows if r["type"] != "Not set"), None)
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("📨 Response Rate", f"{gstats['response_pct']}%",
                          delta=f"{gstats['replied']} of {gstats['entries']} replied", delta_color="off")
                k2.metric("👨‍👩‍👧 Avg Party Size", gstats["avg_party"], help="People per guest entry.")
                k3.metric("📵 No Usable Phone", gstats["no_phone"], help="Blank or invalid number — can't be called or WhatsApped.")
                k4.metric("🏷️ Biggest Group", top_group["type"] if top_group else "—",
                          delta=f"{top_group['people']} people" if top_group else None, delta_color="off")

                with st.expander("👪 Guests by type (how many of each kind)", expanded=True):
                    st.caption(GUEST_TYPE_HELP)
                    type_df = pd.DataFrame(type_rows).rename(columns={
                        "type": "Type", "entries": "Entries", "people": "People", "share_pct": "Share",
                        "yes": "✅ Yes", "maybe": "🤔 Maybe", "pending": "⏳ Awaiting", "no": "❌ No",
                    })[["Type", "Entries", "People", "Share", "✅ Yes", "🤔 Maybe", "⏳ Awaiting", "❌ No"]]
                    t_left, t_right = st.columns([3, 2])
                    t_left.dataframe(
                        type_df, use_container_width=True, hide_index=True,
                        column_config={"Share": st.column_config.ProgressColumn("Share", format="%d%%", min_value=0, max_value=100)},
                    )
                    t_right.bar_chart(pd.Series({r["type"]: r["people"] for r in type_rows}, name="People"))
                    not_set_row = next((r for r in type_rows if r["type"] == "Not set"), None)
                    if not_set_row:
                        st.info(f"🏷️ {not_set_row['entries']} guest entr{'y has' if not_set_row['entries'] == 1 else 'ies have'} no type yet "
                                f"({not_set_row['people']} people) — pick one in the **Type** column of the table below.")
            else:
                st.info("🏷️ **Guest type, 📞 Called and 💬 WhatsApp-sent tracking** will switch on after a one-time database update: "
                        "run the latest `database/schema.sql` in the Supabase SQL Editor (safe to re-run), then open "
                        "**Backup & Settings → Re-check database**.")

            with st.expander("🍽️ Expected headcount for caterer & venue", expanded=False):
                st.caption("People per event, counting guests invited to both events in each. "
                           "Planning figure = Yes + Maybe + Awaiting (everyone who hasn't declined).")
                headcount_rows = []
                for event_label in ("Shaadi", "Reception"):
                    attending = df_guests[df_guests["event_type"].isin([event_label, "Shaadi + Reception"])]
                    by_rsvp = attending.groupby("rsvp")["pax"].sum()
                    headcount_rows.append({
                        "Event": event_label,
                        "Confirmed (Yes)": int(by_rsvp.get("Yes", 0)),
                        "Maybe": int(by_rsvp.get("Maybe", 0)),
                        "Awaiting": int(by_rsvp.get("Pending", 0)),
                        "Declined": int(by_rsvp.get("No", 0)),
                        "Planning figure": int(attending[attending["rsvp"] != "No"]["pax"].sum()),
                    })
                st.dataframe(pd.DataFrame(headcount_rows), use_container_width=True, hide_index=True)

            st.markdown("---")

            # --- VISUAL BREAKDOWN CHARTS ---
            with st.expander("📈 View Geographic Distribution & Event Breakdown", expanded=False):
                col_chart1, col_chart2 = st.columns(2)
                with col_chart1:
                    st.markdown("#### 🏙️ Top Cities / Regions")
                    city_counts = df_guests["city"].replace("", "Not Specified").value_counts().head(5)
                    st.bar_chart(city_counts)
                with col_chart2:
                    st.markdown("#### 🎉 Event Attendance Breakdown")
                    event_counts = df_guests["event_type"].value_counts()
                    st.bar_chart(event_counts)

            st.markdown("---")

            # --- SEARCH & FILTER CONTROLS ---
            filter_cols = st.columns(5 if invite_tracked else 4)
            with filter_cols[0]:
                search_query = st.text_input("🔍 Search Guest Name", placeholder="Type name...", key="directory_search")
            with filter_cols[1]:
                city_filter = st.selectbox("🏙️ Filter City", ["All"] + sorted([str(c) for c in df_guests["city"].dropna().unique() if str(c).strip()]), key="directory_city_filter")
            with filter_cols[2]:
                event_filter = st.selectbox("🎉 Filter Event", ["All", "Shaadi", "Reception", "Shaadi + Reception"], key="directory_event_filter")
            with filter_cols[3]:
                rsvp_filter = st.selectbox("🙋 Filter RSVP", ["All"] + RSVP_OPTIONS, key="directory_rsvp_filter")
            invite_filter = "All"
            if invite_tracked:
                with filter_cols[4]:
                    invite_filter = st.selectbox("✉️ Filter Invite", ["All"] + INVITE_OPTIONS, key="directory_invite_filter")

            type_filter, called_filter, wa_filter, smart_filter = "All", "All", "All", "All"
            if guest_cols_ready:
                filter_cols2 = st.columns(4)
                with filter_cols2[0]:
                    type_filter = st.selectbox("🏷️ Filter Guest Type", ["All"] + GUEST_TYPE_OPTIONS, key="directory_type_filter")
                with filter_cols2[1]:
                    called_filter = st.selectbox("📞 Filter Called", ["All", "Called", "Not called"], key="directory_called_filter")
                with filter_cols2[2]:
                    wa_filter = st.selectbox("💬 Filter WhatsApp", ["All", "Sent", "Not sent"], key="directory_wa_filter")
                with filter_cols2[3]:
                    smart_filter = st.selectbox(
                        "🎯 Quick view", ["All", "📭 Not reached yet", "🔔 Chase for reply", "📵 No usable phone"],
                        key="directory_smart_filter",
                        help="Jump straight to the guests who need action. Matches the KPI cards above.")

            grid_df = df_guests.copy()
            if search_query:
                grid_df = grid_df[grid_df["name"].str.contains(search_query, case=False, na=False)]
            if city_filter != "All":
                grid_df = grid_df[grid_df["city"].astype(str).str.lower() == city_filter.lower()]
            if event_filter != "All":
                grid_df = grid_df[grid_df["event_type"] == event_filter]
            if rsvp_filter != "All":
                grid_df = grid_df[grid_df["rsvp"] == rsvp_filter]
            if invite_filter != "All":
                grid_df = grid_df[grid_df["invite_status"] == invite_filter]
            if type_filter != "All":
                grid_df = grid_df[grid_df["guest_type"] == type_filter]
            if called_filter != "All":
                grid_df = grid_df[grid_df["called"] == (called_filter == "Called")]
            if wa_filter != "All":
                grid_df = grid_df[grid_df["whatsapp_sent"] == (wa_filter == "Sent")]
            if smart_filter != "All":
                reached = pd.Series([guest_reached(r) for r in grid_df.to_dict("records")], index=grid_df.index, dtype=bool)
                pending_rsvp = grid_df["rsvp"] == "Pending"
                no_phone = pd.Series([not whatsapp_number(p) for p in grid_df["phone"]], index=grid_df.index, dtype=bool)
                grid_df = grid_df[{"📭 Not reached yet": ~reached,
                                   "🔔 Chase for reply": reached & pending_rsvp,
                                   "📵 No usable phone": no_phone}[smart_filter]]

            st.caption(f"Showing **{len(grid_df)}** of **{total_rows}** matching records.")

            display_cols = (["name", "side"] + (["guest_type"] if guest_cols_ready else []) + ["city", "phone"]
                            + (["called", "whatsapp_sent"] if guest_cols_ready else [])
                            + ["event_type", "pax", "rsvp"] + (["invite_status"] if invite_tracked else []))
            valid_display_cols = [c for c in display_cols if c in grid_df.columns]
            editable_cols = [c for c in valid_display_cols if c != "side"]
            
            if not grid_df.empty:
                select_all_toggle = st.checkbox("☑️ Select All Filtered Guests", key="select_all_filtered_guests")
                
                grid_df_selectable = grid_df.copy()
                grid_df_selectable.insert(0, "Select", select_all_toggle)
                
                st.caption("✏️ Edit **name, type, city, phone, 📞 called, 💬 WhatsApp sent, event, pax, RSVP or invite status** "
                           "directly in the table, then click **Save Guest Changes**. Tick **Select** to delete guests.")
                # Key includes the active filters so cell edits never get applied to a different set of rows.
                editor_key = "guest_editor_" + "|".join(str(v) for v in (
                    search_query, city_filter, event_filter, rsvp_filter, invite_filter,
                    type_filter, called_filter, wa_filter, smart_filter))
                edited_df = st.data_editor(
                    grid_df_selectable[["Select"] + valid_display_cols],
                    use_container_width=True,
                    hide_index=True,
                    disabled=["side"],
                    column_config={
                        "Select": st.column_config.CheckboxColumn("Select", help="Tick to delete"),
                        "name": st.column_config.TextColumn("Name", required=True),
                        "side": st.column_config.TextColumn("Side"),
                        "guest_type": st.column_config.SelectboxColumn("Type", options=GUEST_TYPE_OPTIONS, required=True, help=GUEST_TYPE_HELP),
                        "city": st.column_config.TextColumn("City"),
                        "phone": st.column_config.TextColumn("Phone"),
                        "called": st.column_config.CheckboxColumn("📞 Called", help="Tick once you have phoned this guest"),
                        "whatsapp_sent": st.column_config.CheckboxColumn("💬 WhatsApp sent", help="Tick once you have sent the WhatsApp message"),
                        "event_type": st.column_config.SelectboxColumn("Event", options=EVENT_OPTIONS, required=True),
                        "pax": st.column_config.NumberColumn("Pax", min_value=1, max_value=50, step=1, required=True),
                        "rsvp": st.column_config.SelectboxColumn("RSVP", options=RSVP_OPTIONS, required=True),
                        "invite_status": st.column_config.SelectboxColumn("Invite", options=INVITE_OPTIONS, required=True),
                    },
                    key=editor_key
                )

                pending_edits = []
                for row_idx in edited_df.index:
                    before_row, after_row = grid_df.loc[row_idx], edited_df.loc[row_idx]
                    changed = {}
                    for col in editable_cols:
                        if col == "pax":
                            old_val, new_val = to_int(before_row[col], 1), to_int(after_row[col], 1)
                        elif col in ("called", "whatsapp_sent"):
                            old_val, new_val = to_bool(before_row[col]), to_bool(after_row[col])
                        else:
                            old_val = "" if pd.isna(before_row[col]) else str(before_row[col]).strip()
                            new_val = "" if pd.isna(after_row[col]) else str(after_row[col]).strip()
                        if old_val != new_val:
                            changed[col] = new_val
                    if changed and pd.notna(before_row["id"]):
                        pending_edits.append((before_row["id"], changed))

                if pending_edits:
                    st.info(f"✏️ {len(pending_edits)} guest(s) edited — click **Save Guest Changes** to apply.")
                if st.button("💾 Save Guest Changes", key="save_guest_changes", disabled=not pending_edits):
                    if any("name" in changed and not changed["name"] for _, changed in pending_edits):
                        st.error("Guest name cannot be empty.")
                    elif is_configured():
                        try:
                            with st.spinner("⏳ Saving guest changes..."):
                                for guest_id, changed in pending_edits:
                                    update_row("guests", guest_id, changed)
                            st.success(f"Saved changes for {len(pending_edits)} guest(s).")
                            st.rerun()
                        except Exception as err:
                            st.error(f"Could not save: {err}. If this mentions a missing column, run database/schema.sql in Supabase.")
                
                selected_rows_to_delete = edited_df[edited_df["Select"] == True]
                
                if len(selected_rows_to_delete) > 0:
                    st.warning(f"⚠️ **{len(selected_rows_to_delete)} guest(s) selected for deletion.**")
                    if st.button("🗑️ Delete Selected Guests", type="primary"):
                        if is_configured():
                            with st.spinner("⏳ Deleting selected guests... Please wait."):
                                for sel_idx in selected_rows_to_delete.index:
                                    guest_id = grid_df.loc[sel_idx, "id"]
                                    if pd.notna(guest_id):
                                        delete_row("guests", guest_id)
                            st.success("Successfully deleted selected guest(s)!")
                            st.rerun()

                # --- CUSTOM WHATSAPP MESSAGE & BROADCAST CENTER ---
                st.markdown("---")
                st.markdown("### 💌 Custom WhatsApp Message & Broadcast Center")
                st.caption("Pick a preset or write your own. Variables: `{name}`, `{event}`, `{date}`. Tip: filter by **RSVP = Pending** or **Invite = Not Sent** first, then send down the list.")

                message_presets = {
                    "Invitation": "Hi {name}, we cordially invite you and your family to join us for our {event} celebrations on {date}! Looking forward to celebrating together.",
                    "RSVP reminder": "Hi {name}, a gentle reminder to confirm your presence at our {event} on {date}. Please reply with the number of people who will attend. 🙏",
                    "Venue & timings": "Hi {name}, looking forward to seeing you at our {event} on {date}! Venue, timings and the full schedule will be shared here shortly. 🪔",
                    "Thank you": "Hi {name}, thank you for being part of our {event} celebrations. Your presence and blessings meant the world to us! 🙏",
                }
                preset_choice = st.selectbox("📋 Message preset", list(message_presets), key="broadcast_preset")

                custom_msg_template = st.text_area(
                    "✏️ Edit Broadcast Message Template",
                    value=message_presets[preset_choice],
                    height=100,
                    key=f"broadcast_template_{preset_choice}",
                    help="Use {name} for the guest's name, {event} for their event and {date} for the wedding date."
                )
                wedding_date_text = wd.strftime("%d %B %Y")

                # --- Who to message: everyone in the current filter, or hand-picked guests ---
                st.markdown("#### 👥 Who to message")
                guest_pool = df_guests[df_guests["id"].notna() & df_guests["phone"].map(lambda p: bool(whatsapp_number(p)))]
                guest_pool = guest_pool.sort_values("name", key=lambda s: s.str.lower())
                pool_ids = [str(i) for i in guest_pool["id"]]
                pool_id_set = set(pool_ids)
                filtered_pool_ids = [str(i) for i in grid_df["id"] if str(i) in pool_id_set]
                # Re-assigning keeps the picks alive while the picker is hidden (and drops deleted guests)
                st.session_state["broadcast_picked"] = [i for i in st.session_state.get("broadcast_picked", []) if i in pool_id_set]

                def _set_picked_guests(ids):
                    st.session_state["broadcast_picked"] = list(ids)

                pick_mode = st.radio(
                    "Send to", ["All filtered guests", "Pick specific guests"], horizontal=True,
                    key="broadcast_mode", label_visibility="collapsed",
                ) == "Pick specific guests"

                if pick_mode:
                    pick_labels = {
                        str(r["id"]): f"{r['name']} · {r['phone']}" + (f" · {r['guest_type']}" if guest_cols_ready else "")
                        for _, r in guest_pool.iterrows()
                    }
                    st.multiselect(
                        "Search and pick guests", pool_ids, key="broadcast_picked",
                        format_func=lambda i: pick_labels.get(i, i),
                        placeholder="Type a name to pick guests (only guests with a valid phone number are listed)",
                    )
                    pick_c1, pick_c2 = st.columns(2)
                    pick_c1.button(f"➕ Pick all {len(filtered_pool_ids)} filtered guests", key="broadcast_pick_filtered",
                                   on_click=_set_picked_guests, args=(filtered_pool_ids,), disabled=not filtered_pool_ids,
                                   use_container_width=True, help="Uses the filters above, then you can add or remove people.")
                    pick_c2.button("🧹 Clear picks", key="broadcast_clear_picks", on_click=_set_picked_guests, args=([],),
                                   disabled=not st.session_state["broadcast_picked"], use_container_width=True)
                    recipients_df = guest_pool[guest_pool["id"].astype(str).isin(st.session_state["broadcast_picked"])]
                else:
                    recipients_df = grid_df
                recipients_people = int(recipients_df["pax"].sum()) if len(recipients_df) else 0
                st.caption(f"Sending to **{len(recipients_df)}** guest entr{'y' if len(recipients_df) == 1 else 'ies'} "
                           f"({recipients_people} people)" + ("" if pick_mode else " — change the filters above to change this list."))

                # --- Attachment: WhatsApp links can't carry files, so the file goes in as a link ---
                st.markdown("#### 📎 Attach a PDF / video / image")
                st.caption("WhatsApp links can only carry text, so the file is added to each message as a tap-to-open link. "
                           "Anyone with the link can open it.")
                attach_mode = st.radio(
                    "Attachment", ["None", "⬆️ Upload a file", "📂 Earlier upload", "🔗 Paste a link"], horizontal=True,
                    key="broadcast_attach_mode", label_visibility="collapsed",
                )
                attach_url, attach_label = "", ""

                def _nice_label(file_name):
                    return re.sub(r"[-_]+", " ", str(file_name).rsplit(".", 1)[0]).strip()

                if attach_mode == "⬆️ Upload a file":
                    up_file = st.file_uploader(f"PDF, video or image (up to {MAX_UPLOAD_MB} MB)", type=media_extensions(),
                                               key="broadcast_upload")
                    if up_file is not None:
                        st.caption(f"{up_file.name} · {human_size(up_file.size)}")
                        if up_file.size > MAX_UPLOAD_MB * 1024 * 1024:
                            st.error(f"This file is larger than {MAX_UPLOAD_MB} MB. Upload it to Google Drive / YouTube (unlisted) "
                                     "and use **🔗 Paste a link** instead.")
                        elif st.button("⬆️ Upload & create link", key="broadcast_upload_btn"):
                            if is_configured():
                                try:
                                    with st.spinner("⏳ Uploading file..."):
                                        st.session_state["broadcast_attachment"] = upload_media(up_file.getvalue(), up_file.name)
                                    st.success("Uploaded! The link is now added to every message below.")
                                except Exception as err:
                                    st.error(f"Could not upload: {err}. Re-run the latest database/schema.sql in Supabase "
                                             "(it creates the file bucket), or use **🔗 Paste a link**.")
                    uploaded_media = st.session_state.get("broadcast_attachment")
                    if uploaded_media:
                        attach_url, attach_label = uploaded_media["url"], _nice_label(uploaded_media["name"])
                        st.caption(f"📎 Attached: **{uploaded_media['name']}**")
                elif attach_mode == "📂 Earlier upload":
                    try:
                        media_files = list_media()
                    except Exception:
                        media_files = None
                    if media_files is None:
                        st.warning("Could not read the file bucket. Re-run the latest database/schema.sql in Supabase, "
                                   "or use **🔗 Paste a link**.")
                    elif not media_files:
                        st.info("Nothing uploaded yet. Use **⬆️ Upload a file** first.")
                    else:
                        by_path = {m["path"]: m for m in media_files}
                        chosen_path = st.selectbox("Choose a file", list(by_path), key="broadcast_media_pick",
                                                   format_func=lambda p: by_path[p]["name"])
                        attach_url, attach_label = by_path[chosen_path]["url"], _nice_label(by_path[chosen_path]["name"])
                elif attach_mode == "🔗 Paste a link":
                    link_text = st.text_input("File link", key="broadcast_link", placeholder="https://drive.google.com/… or https://youtu.be/…",
                                              help="Google Drive: Share → Anyone with the link. YouTube: upload as Unlisted. Best for videos over 50 MB.")
                    attach_label = st.text_input("Label (optional)", key="broadcast_link_label", placeholder="e.g. Invitation video").strip()
                    if link_text.strip() and not is_http_url(link_text):
                        st.warning("That doesn't look like a link. It must start with http:// or https://")
                    else:
                        attach_url = link_text.strip()

                def _broadcast_message(guest_row):
                    text = render_template(
                        custom_msg_template,
                        name=guest_row["name"],
                        event=guest_row.get("event_type", "wedding"),
                        date=wedding_date_text,
                    )
                    return with_attachment(text, attach_url, attach_label)

                if len(recipients_df) > 0:
                    st.text_area("👁️ Preview (first guest in the list)", _broadcast_message(recipients_df.iloc[0]),
                                 height=170, disabled=True)

                with st.expander("📇 Want to send the real file (not a link)? Use a WhatsApp Broadcast list"):
                    st.markdown(
                        "WhatsApp doesn't let any app create a Broadcast list for you, but you can do it in 2 minutes:\n"
                        "1. Download the contacts file below and open it on your phone → **Add all contacts**.\n"
                        "2. WhatsApp → **Chats → ⋮ / New broadcast** → tick the guests (up to 256 per list).\n"
                        "3. Attach the PDF / video once and send.\n\n"
                        "Guests only receive broadcasts if they have saved *your* number."
                    )
                    vcf_text = guests_to_vcf(recipients_df.to_dict("records"))
                    st.download_button(f"📇 Download {vcf_text.count('BEGIN:VCARD')} contact(s) (.vcf)", data=vcf_text.encode("utf-8"),
                                       file_name="wedding-guests.vcf", mime="text/vcard", key="broadcast_vcf",
                                       disabled=not vcf_text)

                with st.expander(f"🚀 View Broadcast Queue ({len(recipients_df)} guest{'s' if len(recipients_df) != 1 else ''})", expanded=True):
                    valid_broadcast_count = 0
                    invalid_numbers = []
                    wa_unsent_ids = []
                    if guest_cols_ready:
                        st.caption("✅ = already marked as WhatsApp sent. Send the messages, then use "
                                   "**Mark … as WhatsApp sent** below the list (or tick the box in the table).")
                    for _, row in recipients_df.iterrows():
                        wa_number = whatsapp_number(row.get("phone", ""))
                        if not wa_number:
                            if str(row.get("phone", "")).strip():
                                invalid_numbers.append(str(row["name"]))
                            continue
                        valid_broadcast_count += 1
                        already_sent = guest_cols_ready and to_bool(row.get("whatsapp_sent"))
                        if guest_cols_ready and not already_sent and pd.notna(row.get("id")):
                            wa_unsent_ids.append(row["id"])
                        formatted_msg = _broadcast_message(row)
                        wa_url = f"https://wa.me/{wa_number}?text={urllib.parse.quote(formatted_msg)}"

                        b_cols = st.columns([3, 2, 2, 2])
                        b_cols[0].write(f"{'✅ ' if already_sent else ''}**{row['name']}**")
                        b_cols[1].write(f"📞 {row.get('phone', '')}")
                        b_cols[2].write(f"🎉 {row['event_type']}")
                        b_cols[3].markdown(f"[{'🔁 Send again' if already_sent else '💬 Send WhatsApp'}]({wa_url})", unsafe_allow_html=True)

                    if valid_broadcast_count == 0:
                        st.info("No guests to message yet. " + ("Pick guests above." if pick_mode else
                                "None of the filtered guests have valid phone numbers entered. Add phone numbers via Quick Edit or Quick Add to enable broadcasting."))
                    if invalid_numbers:
                        st.warning(f"📵 {len(invalid_numbers)} guest(s) have phone numbers that don't look valid: " + ", ".join(invalid_numbers[:10]) + ("…" if len(invalid_numbers) > 10 else ""))

                if guest_cols_ready and len(recipients_df) > 0:
                    if st.button(f"✅ Mark {len(wa_unsent_ids)} {'picked' if pick_mode else 'filtered'} guest(s) as WhatsApp sent", key="mark_wa_sent", disabled=not wa_unsent_ids,
                                 help="Only guests with a valid phone number who are not already marked."):
                        if is_configured():
                            try:
                                with st.spinner("⏳ Updating WhatsApp status..."):
                                    for guest_id in wa_unsent_ids:
                                        update_row("guests", guest_id, {"whatsapp_sent": True})
                                st.success("Marked as WhatsApp sent!")
                                st.rerun()
                            except Exception as err:
                                st.error(f"Could not update: {err}")

                if invite_tracked and len(grid_df) > 0:
                    to_mark = grid_df[(grid_df["invite_status"] == "Not Sent") & grid_df["id"].notna()]
                    if st.button(f"✅ Mark {len(to_mark)} filtered 'Not Sent' guest(s) as Sent", key="mark_invites_sent", disabled=to_mark.empty):
                        if is_configured():
                            try:
                                with st.spinner("⏳ Updating invite status..."):
                                    for guest_id in to_mark["id"]:
                                        update_row("guests", guest_id, {"invite_status": "Sent"})
                                st.success("Marked as Sent!")
                                st.rerun()
                            except Exception as err:
                                st.error(f"Could not update: {err}")
            else:
                st.info("No guests match your current filters.")
        else:
            st.warning("⚠️ No guest records found in the database. Use Quick Add or Excel Upload to start!")
    # --- TAB 2: Room Allocations ---
    with tab2:
        st.markdown("### 🏨 Room Allocations & Stay Manager")
        rooms_ready = has_columns("rooms", "side", "hotel", "adults", "children", "room_type", "notes")
        if not rooms_ready:
            st.warning("Room allocation needs a few new database columns. Run the latest `database/schema.sql` "
                       "in the Supabase SQL Editor (it is safe to re-run), then refresh this page.")
        else:
            room_rows = filter_by_side(safe_rows("rooms", 500))
            room_df = pd.DataFrame(room_rows) if room_rows else pd.DataFrame()
            for col in ["id", "hotel", "room_no", "room_type", "guest_name", "adults", "children", "check_in", "check_out", "notes", "side"]:
                if col not in room_df.columns:
                    room_df[col] = None
            if not room_df.empty:
                room_df["hotel"] = [str(first_value(r, "hotel", "building_hotel")) for r in room_df.to_dict("records")]
                room_df["guest_name"] = [str(first_value(r, "guest_name", "guest_family")) for r in room_df.to_dict("records")]
                room_df["adults"] = [to_int(v) for v in room_df["adults"]]
                room_df["children"] = [to_int(v) for v in room_df["children"]]
                room_df["check_in"] = [parse_date(v) for v in room_df["check_in"]]
                room_df["check_out"] = [parse_date(v) for v in room_df["check_out"]]

            r_conflicts = find_room_conflicts(room_rows)
            m1, m2, m3 = st.columns(3)
            m1.metric("🛏️ Rooms allocated", len(room_df))
            m2.metric("👥 People housed", int(room_df["adults"].sum() + room_df["children"].sum()) if not room_df.empty else 0)
            m3.metric("⚠️ Double bookings", len(r_conflicts))
            for first, second in r_conflicts:
                st.error(f"Room **{first_value(first, 'room_no')}** at {first_value(first, 'hotel', 'building_hotel', default='the venue')} "
                         f"is booked for both **{first_value(first, 'guest_name', 'guest_family')}** and "
                         f"**{first_value(second, 'guest_name', 'guest_family')}** on overlapping dates.")

            if not IS_PUBLIC:
                with st.expander("➕ Allocate a room", expanded=room_df.empty):
                    known_guests = sorted({str(g.get("name", "")).strip() for g in filter_by_side(safe_rows("guests", 1000)) if str(g.get("name", "")).strip()})
                    with st.form("room_alloc_form", clear_on_submit=True):
                        rc1, rc2, rc3 = st.columns(3)
                        r_hotel = rc1.text_input("Hotel / Venue", placeholder="e.g., Hotel Sai Palace")
                        r_no = rc2.text_input("Room No. *", placeholder="e.g., 204")
                        r_type = rc3.selectbox("Room type", ["Standard", "Deluxe", "Suite", "Dormitory", "Family room", "Other"])
                        rg1, rg2 = st.columns(2)
                        r_guest_pick = rg1.selectbox("Guest / family (from guest list)", ["— type below —"] + known_guests)
                        r_guest_text = rg2.text_input("…or type a name", placeholder="e.g., Mama's family")
                        ra1, ra2, ra3, ra4 = st.columns(4)
                        r_adults = ra1.number_input("Adults", min_value=0, max_value=20, value=2, step=1)
                        r_children = ra2.number_input("Children", min_value=0, max_value=20, value=0, step=1)
                        r_in = ra3.date_input("Check-in", value=wd - timedelta(days=1))
                        r_out = ra4.date_input("Check-out", value=wd + timedelta(days=1))
                        r_notes = st.text_input("Notes", placeholder="e.g., Ground floor needed, elderly guests")
                        if st.form_submit_button("🛏️ Save room allocation", type="primary"):
                            guest_label = r_guest_text.strip() or (r_guest_pick if r_guest_pick != "— type below —" else "")
                            if not r_no.strip() or not guest_label:
                                st.error("Please enter a room number and who is staying there.")
                            elif r_out < r_in:
                                st.error("Check-out cannot be before check-in.")
                            elif is_configured():
                                try:
                                    insert_row("rooms", {
                                        "wedding_id": st.session_state.wedding_id,
                                        "side": st.session_state.selected_side if st.session_state.selected_side != "both" else "common",
                                        "hotel": r_hotel.strip(),
                                        "room_no": r_no.strip(),
                                        "room_type": r_type,
                                        "guest_name": guest_label,
                                        "adults": int(r_adults),
                                        "children": int(r_children),
                                        "check_in": r_in.isoformat(),
                                        "check_out": r_out.isoformat(),
                                        "notes": r_notes.strip(),
                                    })
                                    st.success("Room allocation saved!")
                                    st.rerun()
                                except Exception as err:
                                    st.error(f"Database error: {err}")

            if room_df.empty:
                st.info("No rooms allocated yet. Use **Allocate a room** above to start.")
            else:
                room_df = room_df.sort_values(["check_in", "hotel", "room_no"], na_position="last").reset_index(drop=True)
                room_cols = ["hotel", "room_no", "room_type", "guest_name", "adults", "children", "check_in", "check_out", "notes"]
                grid = room_df[["id"] + room_cols].copy()
                grid.insert(0, "Select", False)
                room_editor = st.data_editor(
                    grid.drop(columns=["id"]),
                    use_container_width=True,
                    hide_index=True,
                    key=f"room_editor_{len(grid)}",
                    column_config={
                        "Select": st.column_config.CheckboxColumn("Select", help="Tick to delete"),
                        "hotel": st.column_config.TextColumn("Hotel"),
                        "room_no": st.column_config.TextColumn("Room", required=True),
                        "room_type": st.column_config.SelectboxColumn("Type", options=["Standard", "Deluxe", "Suite", "Dormitory", "Family room", "Other"]),
                        "guest_name": st.column_config.TextColumn("Guest / family", required=True),
                        "adults": st.column_config.NumberColumn("Adults", min_value=0, max_value=20, step=1),
                        "children": st.column_config.NumberColumn("Children", min_value=0, max_value=20, step=1),
                        "check_in": st.column_config.DateColumn("Check-in"),
                        "check_out": st.column_config.DateColumn("Check-out"),
                        "notes": st.column_config.TextColumn("Notes"),
                    },
                )

                room_changes = []
                for idx in range(len(grid)):
                    changed = {}
                    for col in room_cols:
                        old_val, new_val = room_df.at[idx, col], room_editor.at[idx, col]
                        if col in ("adults", "children"):
                            old_val, new_val = to_int(old_val), to_int(new_val)
                        elif col in ("check_in", "check_out"):
                            old_val, new_val = parse_date(old_val), parse_date(new_val)
                        else:
                            old_val = "" if pd.isna(old_val) else str(old_val).strip()
                            new_val = "" if pd.isna(new_val) else str(new_val).strip()
                        if old_val != new_val:
                            changed[col] = new_val.isoformat() if hasattr(new_val, "isoformat") else new_val
                    if changed and pd.notna(room_df.at[idx, "id"]):
                        room_changes.append((room_df.at[idx, "id"], changed))

                if room_changes:
                    st.info(f"✏️ {len(room_changes)} room(s) edited — click **Save room changes** to apply.")
                if st.button("💾 Save room changes", key="save_room_changes", disabled=not room_changes):
                    if any("room_no" in c and not c["room_no"] for _, c in room_changes):
                        st.error("Room number cannot be empty.")
                    elif is_configured():
                        try:
                            for room_id, changed in room_changes:
                                update_row("rooms", room_id, changed)
                            st.success("Room changes saved!")
                            st.rerun()
                        except Exception as err:
                            st.error(f"Could not save: {err}")

                picked = [room_df.at[i, "id"] for i in range(len(grid)) if bool(room_editor.at[i, "Select"]) and pd.notna(room_df.at[i, "id"])]
                if picked:
                    st.warning(f"⚠️ **{len(picked)} room allocation(s) selected for deletion.**")
                    if st.button("🗑️ Delete selected rooms", type="primary", key="delete_rooms"):
                        if is_configured():
                            try:
                                for room_id in picked:
                                    delete_row("rooms", room_id)
                                st.success("Deleted!")
                                st.rerun()
                            except Exception as err:
                                st.error(f"Could not delete: {err}")

    # --- TAB 3: Quick Add (tagged to your logged-in side) ---
    with tab3:
        st.markdown(f"### ⚡ Continuous Quick Add ({selected_profile} Side)")
        st.caption(f"Entries added here are automatically tagged as **{st.session_state.selected_side}**.")

        if "last_added_guest" not in st.session_state:
            st.session_state.last_added_guest = ""

        with st.form("continuous_guest_form", clear_on_submit=True):
            g_col1, g_col2 = st.columns(2)
            quick_name = g_col1.text_input("Guest Name / Family Name *", placeholder="e.g. Ramesh Sharma & Family")
            quick_city = g_col2.text_input("City (Optional)", placeholder="e.g. Mumbai")

            q_col3, q_col4, q_col5 = st.columns(3)
            quick_phone = q_col3.text_input("Phone (Optional)", placeholder="9876543210")
            quick_event = q_col4.selectbox("Event Attendance *", ["Shaadi + Reception", "Shaadi", "Reception"])
            quick_pax = q_col5.number_input("No. of People (Pax) *", min_value=1, max_value=50, value=1, step=1)

            quick_type, quick_called, quick_wa = "Not set", False, False
            if guest_cols_ready:
                t_col1, t_col2, t_col3 = st.columns(3)
                quick_type = t_col1.selectbox("Guest Type", GUEST_TYPE_OPTIONS, help=GUEST_TYPE_HELP, key="quick_guest_type")
                quick_called = t_col2.checkbox("📞 Already called", key="quick_called")
                quick_wa = t_col3.checkbox("💬 WhatsApp already sent", key="quick_wa_sent")
            else:
                st.caption("🏷️ Guest type and call/WhatsApp tracking appear here after the database update (see People → Guest Directory).")

            add_another = st.form_submit_button(f"➕ Save {selected_profile} Guest", type="primary", use_container_width=True)

            if add_another:
                if is_configured() and quick_name:
                    cleaned_name = quick_name.strip()
                    payload = {
                        "wedding_id": st.session_state.wedding_id,
                        "name": cleaned_name,
                        "side": st.session_state.selected_side,
                        "city": quick_city.strip(),
                        "phone": quick_phone.strip(),
                        "event_type": quick_event,
                        "pax": int(quick_pax)
                    }
                    if guest_cols_ready:
                        payload.update({"guest_type": quick_type, "called": bool(quick_called), "whatsapp_sent": bool(quick_wa)})
                    try:
                        with st.spinner("⏳ Saving guest to database..."):
                            insert_row("guests", payload)
                        type_note = f", {quick_type}" if quick_type != "Not set" else ""
                        st.session_state.last_added_guest = f"{cleaned_name} ({quick_event} - {quick_pax} pax{type_note})"
                        st.rerun()
                    except Exception as err:
                        st.error(f"Database error: {err}")
                elif not quick_name:
                    st.error("Please enter a guest name.")

        if st.session_state.last_added_guest:
            st.success(f"✅ Successfully added {selected_profile} guest: **{st.session_state.last_added_guest}**!")

    # --- TAB 4: Step-by-Step Voice Assistant (your logged-in side) ---
    with tab4:
        st.markdown(f"### 🎙️ Step-by-Step Voice Assistant ({selected_profile} Side)")
        st.info("🎤 **Tap your keyboard microphone** for each box below, specify event details, and click save!")

        if "voice_success_msg" not in st.session_state:
            st.session_state.voice_success_msg = ""

        with st.form("step_voice_form", clear_on_submit=True):
            v_name = st.text_input("1️⃣ What is the Guest's Name / Family Name?", placeholder="Tap mic on keyboard and say name...")
            v_city = st.text_input("2️⃣ Which City are they from?", placeholder="Tap mic and say city...")
            v_phone = st.text_input("3️⃣ What is their Phone Number?", placeholder="Tap mic and say phone number...")
            
            v_col1, v_col2 = st.columns(2)
            v_event = v_col1.selectbox("4️⃣ Event Attendance *", ["Shaadi + Reception", "Shaadi", "Reception"], key="voice_event_type")
            v_pax = v_col2.number_input("5️⃣ Number of People (Pax) *", min_value=1, max_value=50, value=1, step=1, key="voice_pax")
            v_type = "Not set"
            if guest_cols_ready:
                v_type = st.selectbox("6️⃣ Guest Type", GUEST_TYPE_OPTIONS, help=GUEST_TYPE_HELP, key="voice_guest_type")
            
            save_spoken_guest = st.form_submit_button(f"💾 Save {selected_profile} Guest", type="primary", use_container_width=True)

            if save_spoken_guest:
                if is_configured() and v_name.strip():
                    cleaned_name = v_name.strip().title()
                    payload = {
                        "wedding_id": st.session_state.wedding_id,
                        "name": cleaned_name,
                        "side": st.session_state.selected_side,
                        "city": v_city.strip().title(),
                        "phone": v_phone.strip(),
                        "event_type": v_event,
                        "pax": int(v_pax)
                    }
                    if guest_cols_ready:
                        payload["guest_type"] = v_type
                    try:
                        with st.spinner("⏳ Saving voice entry..."):
                            insert_row("guests", payload)
                        st.session_state.voice_success_msg = f"Successfully added {selected_profile} guest **{cleaned_name}** ({v_event}, {v_pax} pax)!"
                        st.rerun()
                    except Exception as err:
                        st.error(f"Error saving: {err}")
                else:
                    st.warning("Please provide at least a guest name.")

        if st.session_state.voice_success_msg:
            st.success(f"🎉 {st.session_state.voice_success_msg}")
            st.session_state.voice_success_msg = ""

    # --- TAB 5: Excel / CSV Upload ---
    with tab5:
        st.markdown("### 📁 Excel / CSV File Upload")
        st.caption("Upload your spreadsheet containing columns like name, side, city, and phone. "
                   "An optional **type** / **relation** column (e.g. Friend, Brother, Cousin) fills the guest type automatically.")
        
        uploaded_file = st.file_uploader("Choose an Excel or CSV file", type=["csv", "xlsx", "xls"])
        
        if uploaded_file is not None:
            try:
                file_name_lower = uploaded_file.name.lower()
                if file_name_lower.endswith('.csv'):
                    upload_df = pd.read_csv(uploaded_file)
                else:
                    upload_df = pd.read_excel(uploaded_file)
                
                # CRITICAL: Strip whitespace from column headers (e.g. 'side ' -> 'side')
                upload_df.columns = [str(c).strip().lower() for c in upload_df.columns]
                
                st.markdown("#### 🔍 File Preview & Summary:")
                st.info(f"Total rows found in file: **{len(upload_df)}** | Detected Columns: **{list(upload_df.columns)}**")
                st.dataframe(upload_df.head(), use_container_width=True)
                
                if st.button("🚀 Confirm & Import All Records", type="primary", use_container_width=True):
                    if is_configured():
                        success_count = 0
                        error_details = []
                        
                        name_col = next((c for c in ["name", "guest name", "fullname", "full name"] if c in upload_df.columns), None)
                        side_col = next((c for c in ["side", "family side", "category"] if c in upload_df.columns), None)
                        city_col = next((c for c in ["city", "town", "location"] if c in upload_df.columns), None)
                        phone_col = next((c for c in ["phone", "mobile", "contact", "number"] if c in upload_df.columns), None)
                        type_col = next((c for c in ["guest type", "guest_type", "type", "relation", "relationship"] if c in upload_df.columns), None)
                        
                        if not name_col and len(upload_df.columns) > 0:
                            name_col = upload_df.columns[0]
                            
                        with st.spinner("⏳ Uploading and processing file records..."):
                            for idx, row in upload_df.iterrows():
                                g_name = str(row.get(name_col, "")).strip() if name_col else ""
                                if g_name and g_name.lower() != "nan":
                                    # Strict file parsing matching excel side column or falling back to groom
                                    g_side = "groom"
                                    if side_col:
                                        raw_side = str(row.get(side_col, "")).strip().lower()
                                        if "bride" in raw_side:
                                            g_side = "bride"
                                        elif "groom" in raw_side:
                                            g_side = "groom"
                                            
                                    g_city = str(row.get(city_col, "")).strip() if city_col else ""
                                    if g_city.lower() == "nan": g_city = ""
                                    
                                    g_phone = str(row.get(phone_col, "")).strip() if phone_col else ""
                                    if g_phone.lower() == "nan": g_phone = ""
                                    
                                    payload = {
                                        "wedding_id": st.session_state.wedding_id,
                                        "name": g_name,
                                        "side": g_side,
                                        "city": g_city,
                                        "phone": g_phone
                                    }
                                    if guest_cols_ready and type_col:
                                        payload["guest_type"] = guess_guest_type(row.get(type_col), GUEST_TYPE_OPTIONS)
                                    try:
                                        insert_row("guests", payload)
                                        success_count += 1
                                    except Exception as db_err:
                                        error_details.append(f"Row {idx+2} ({g_name}): {str(db_err)}")
                                        
                        st.success(f"🎉 Successfully imported {success_count} guest(s)!")
                        if error_details:
                            st.warning(f"⚠️ {error_details[0]}")
                        else:
                            st.rerun()
            except Exception as e:
                st.error(f"⚠️ Could not read the uploaded file. Error details: {e}")

    with tab_lifafa:
        render_lifafa(
            rows_loader=lambda: filter_by_side(list_rows("lifafa", st.session_state.wedding_id, limit=2000)),
            insert_row=insert_row, update_row=update_row, delete_row=delete_row, is_configured=is_configured,
            side=st.session_state.get("selected_side", "both"),
            event_names=[f["name"] for f in function_rows() if f["name"]],
            wedding_id=st.session_state.wedding_id,
        )
# ---------- Money ----------
elif page == "💰 Money":
    page_header("💰 Money", "Budget ledger, vendor payments, dues and alerts")
    
    money_tab1, money_tab2, money_tab3 = st.tabs(["📊 Budget Ledger", "💳 Payments & Dues & History", "🚨 Dues & Alerts"])
    
    # Custom CSS to increase table font size across the money section
    st.markdown("""
        <style>
        /* Increase dataframe table font size */
        div[data-testid="stDataFrame"] div.dvn-scroller {
            font-size: 16px !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Budget Ledger Tab implementation strictly filtering out null, empty, or zero-value records
    with money_tab1:
        st.markdown("### 📊 Budget Ledger & Financial Overview")
        st.caption("Track planned allocations versus actual commitments with strict budget guardrails and real-time financial health indicators.")

        # 1. Fetch existing budgets from database for the current active wedding and side filter
        budget_rows = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=500))

        preset_budget_categories = [
            "Venue", "Catering", "Decor", "Photography & Videography", 
            "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
            "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
        ]

        col_left, col_right = st.columns([1, 1.3])

        with col_left:
            st.markdown("#### ✍️ Add / Update Category Budget")
            with st.form("budget_ledger_form"):
                b_category = st.selectbox("📂 Select Category", preset_budget_categories, key="ledger_cat_sel")
                
                b_planned = st.number_input("Planned Budget (₹)", min_value=0.0, step=5000.0, value=50000.0, key="ledger_planned_input")
                st.caption(f"💬 In Words: **{number_to_indian_words(b_planned)}**")
                
                b_actual = st.number_input("Actual / Committed Amount (₹)", min_value=0.0, step=1000.0, value=0.0, key="ledger_actual_input")
                st.caption(f"💬 In Words: **{number_to_indian_words(b_actual)}**")
                
                b_notes = st.text_input("Notes / Remarks", placeholder="e.g., Estimated with advance paid")

                submit_budget_btn = st.form_submit_button("💾 Save Budget Record")

                if submit_budget_btn:
                    # STRICT MATHEMATICAL VALIDATION: BLOCK OVER-BUDGETING ENTRIES IMMEDIATELY
                    if b_actual > b_planned:
                        st.error(f"❌ Error: Actual or committed amount (₹{b_actual:,.0f}) cannot exceed the Planned Budget (₹{b_planned:,.0f}). Please adjust your figures.")
                    elif is_configured():
                        current_side_val = st.session_state.get("selected_side", "bride")
                        existing_entry_id = None
                        if budget_rows:
                            for row in budget_rows:
                                if str(row.get("category", "")).strip().lower() == b_category.strip().lower():
                                    existing_entry_id = row.get("id")
                                    break
                        
                        budget_payload = {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            "category": b_category,
                            "planned": b_planned,
                            "actual": b_actual,
                            "notes": b_notes
                        }

                        if existing_entry_id:
                            update_row("budgets", existing_entry_id, budget_payload)
                            st.success(f"Updated budget for **{b_category}** successfully.")
                        else:
                            insert_row("budgets", budget_payload)
                            st.success(f"Added budget for **{b_category}** successfully.")
                        st.rerun()

            st.markdown("---")
            st.markdown("#### ⚙️ Manage Category")
            
            # Prepare clean validated rows for management and display
            active_saved_categories = []
            df_grouped = pd.DataFrame()
            
            if budget_rows:
                df_b_raw = pd.DataFrame(budget_rows)
                if not df_b_raw.empty and "category" in df_b_raw.columns:
                    df_b_raw["category_clean"] = df_b_raw["category"].astype(str).str.strip()
                    df_b_raw["planned_num"] = pd.to_numeric(df_b_raw["planned"], errors="coerce").fillna(0.0)
                    df_b_raw["actual_num"] = pd.to_numeric(df_b_raw["actual"], errors="coerce").fillna(0.0)
                    
                    # STRICT PRUNING: Drop any empty, NaN, or completely zeroed category rows
                    df_b_valid = df_b_raw[
                        (df_b_raw["category_clean"] != "") & 
                        (df_b_raw["category_clean"].str.lower() != "nan") & 
                        ((df_b_raw["planned_num"] > 0) | (df_b_raw["actual_num"] > 0))
                    ]
                    
                    if not df_b_valid.empty:
                        df_grouped = df_b_valid.groupby("category_clean", as_index=False).agg({
                            "planned_num": "sum",
                            "actual_num": "sum"
                        })
                        active_saved_categories = df_grouped["category_clean"].tolist()

            if active_saved_categories:
                m_sub_col1, m_sub_col2 = st.columns([1.3, 1])
                
                with m_sub_col1:
                    cat_to_modify = st.selectbox("Select Category", active_saved_categories, key="mod_cat_selector", label_visibility="collapsed")
                
                with m_sub_col2:
                    if st.button("🗑️ Delete", type="secondary", use_container_width=True):
                        if is_configured():
                            client = get_client()
                            try:
                                client.table("budgets").delete().eq("wedding_id", st.session_state.wedding_id).ilike("category", cat_to_modify).execute()
                                st.success(f"Deleted budget for **{cat_to_modify}**.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error deleting record: {e}")
                
                st.caption("💡 To update values, submit a new valid record for the category using the form above.")
            else:
                st.info("No active budget categories available for management.")

            st.markdown("---")
            st.markdown("#### 🥧 Actual Spending Share by Category")
            
            if not df_grouped.empty:
                df_pie = df_grouped[df_grouped["actual_num"] > 0]
                if not df_pie.empty:
                    import plotly.express as px
                    fig_pie = px.pie(
                        df_pie, 
                        names="category_clean", 
                        values="actual_num", 
                        hole=0.4
                    )
                    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                    fig_pie.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=260)
                    st.plotly_chart(fig_pie, use_container_width=True)
                else:
                    st.info("💡 Add actual or committed expenses to active categories to view the spending share chart.")
            else:
                st.info("No budget entries created yet.")

        with col_right:
            st.markdown("#### 📋 Budget Breakdown Table (Active Categories)")

            if not df_grouped.empty:
                df_grouped["remaining_num"] = df_grouped["planned_num"] - df_grouped["actual_num"]

                display_df = pd.DataFrame({
                    "Category": df_grouped["category_clean"],
                    "Planned (₹)": df_grouped["planned_num"],
                    "Actual (₹)": df_grouped["actual_num"],
                    "Remaining (₹)": df_grouped["remaining_num"]
                })

                # Clean fixed-height scrollable dataframe showing exact added items with zero empty padding rows
                st.dataframe(display_df, use_container_width=True, hide_index=True, height=min(250, 75 + (len(display_df) * 35)))

                tot_planned = df_grouped["planned_num"].sum()
                tot_actual = df_grouped["actual_num"].sum()
                tot_remaining = tot_planned - tot_actual

                m_col1, m_col2, m_col3 = st.columns(3)
                m_col1.metric("Total Planned", f"₹{tot_planned:,.0f}")
                m_col2.metric("Total Actual", f"₹{tot_actual:,.0f}")
                m_col3.metric("Net Buffer", f"₹{tot_remaining:,.0f}", delta=f"{(tot_actual/tot_planned)*100:.1f}% Utilized" if tot_planned > 0 else "0% Utilized", delta_color="inverse")
            else:
                st.info("No active budget categories found. Add categories using the form on the left.")

    with money_tab2:
        st.markdown("### 💳 Category-Wise Payments, Advances & Installments")
        st.caption("Select a category, choose your vendor, and log disbursements with strict contract and balance checks.")
        
        # 1. Fetch saved vendors, budget ledger, and payments from database
        saved_vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
        budget_rows = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=500))
        all_payments = filter_by_side(list_rows("payments", st.session_state.wedding_id, limit=500))
        
        preset_pay_categories = [
            "Venue", "Catering", "Decor", "Photography & Videography", 
            "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
            "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
        ]
        
        # Category Selector
        selected_pay_cat = st.selectbox("📂 Select Expense Category", preset_pay_categories, key="pay_cat_selector")

        # Filter saved vendors matching this category (case-insensitive check)
        category_vendors = []
        if saved_vendors:
            category_vendors = [
                v.get("name") for v in saved_vendors 
                if v.get("name") and str(v.get("category", "")).strip().lower() == selected_pay_cat.strip().lower()
            ]
            
        col_form, col_summary = st.columns([1.2, 1])
        
        with col_form:
            st.markdown(f"#### Log Transaction for: **{selected_pay_cat}**")
            
            if category_vendors:
                chosen_vendor = st.selectbox("Select Booked Vendor", category_vendors, key=f"vendor_sel_{selected_pay_cat}")
                
                # Calculate existing total contract and already paid amounts for this specific vendor
                existing_vendor_contract = 0.0
                already_paid_sum = 0.0
                if all_payments:
                    df_check = pd.DataFrame(all_payments)
                    if "payee" in df_check.columns:
                        v_matched = df_check[df_check["payee"].astype(str).str.strip().str.lower() == chosen_vendor.strip().lower()]
                        if not v_matched.empty:
                            if "total_contract" in v_matched.columns:
                                existing_vendor_contract = float(v_matched["total_contract"].fillna(0).max())
                            if "amount" in v_matched.columns:
                                already_paid_sum = float(v_matched["amount"].fillna(0).sum())
                
                remaining_contract_balance = max(0.0, existing_vendor_contract - already_paid_sum)
                
                # Check if the contract is already fully settled (Remaining Balance is 0)
                is_fully_settled = (existing_vendor_contract > 0 and remaining_contract_balance <= 0)
                
                if is_fully_settled:
                    st.success(f"🎉 **Contract Fully Settled!**\n\nVendor **{chosen_vendor}** has reached a remaining balance of **₹0**. No further payments can be logged for this contract.")
                else:
                    with st.form(f"payment_form_{selected_pay_cat}"):
                        # Single unified payment amount input field to completely prevent state/type confusion
                        status = st.selectbox(
                            "Payment Type", 
                            ["Advance Payment", "Partial Payment", "Full Amount Payment"], 
                            key=f"status_type_{selected_pay_cat}"
                        )
                        
                        p_col1, p_col2 = st.columns(2)
                        
                        # Contract Amount logic with Number-to-Words
                        if existing_vendor_contract > 0:
                            total_contract_amount = existing_vendor_contract
                            p_col1.info(f"📋 Saved Contract: **₹{total_contract_amount:,.0f}**\n\n💡 Already Paid: **₹{already_paid_sum:,.0f}**\n\n📌 **Remaining: ₹{remaining_contract_balance:,.0f}**")
                        else:
                            total_contract_amount = p_col1.number_input("Total Vendor Contract Amount (₹)", min_value=0.0, step=1000.0, value=10000.0, key=f"tot_amt_{selected_pay_cat}")
                            p_col1.caption(f"💬 In Words: **{number_to_indian_words(total_contract_amount)}**")
                        
                        # Disbursement input with Number-to-Words
                        default_input_val = remaining_contract_balance if (existing_vendor_contract > 0 and status == "Full Amount Payment") else 1000.0
                        disbursement_amount = p_col2.number_input("Disbursement Amount (₹)", min_value=0.0, step=100.0, value=default_input_val, key=f"disburse_amt_{selected_pay_cat}")
                        p_col2.caption(f"💬 In Words: **{number_to_indian_words(disbursement_amount)}**")
                        
                        p_col3, p_col4 = st.columns(2)
                        payment_date = p_col3.date_input("Payment Date", value=date.today())
                        notes_trail = p_col4.text_input("Transaction Notes", placeholder="e.g., UPI transfer / Milestone installment")
                        
                        submit_payment_btn = st.form_submit_button("➕ Log Transaction Record")
                        
                        if submit_payment_btn:
                            if is_configured() and chosen_vendor:
                                current_ref_contract = existing_vendor_contract if existing_vendor_contract > 0 else total_contract_amount
                                current_ref_remaining = max(0.0, current_ref_contract - already_paid_sum)
                                
                                # STRICT MATHEMATICAL VALIDATION: STOP USER IMMEDIATELY ON ANY OVERFLOW WITH NO AUTO-CORRECTION
                                if disbursement_amount > current_ref_contract:
                                    st.error(f"❌ Error: Payment amount (₹{disbursement_amount:,.0f}) exceeds the Total Contract Amount of ₹{current_ref_contract:,.0f}.")
                                elif existing_vendor_contract > 0 and disbursement_amount > current_ref_remaining:
                                    st.error(f"❌ Error: Payment amount (₹{disbursement_amount:,.0f}) exceeds your current remaining balance of ₹{current_ref_remaining:,.0f}. You cannot pay more than what is left on the contract.")
                                else:
                                    # Automatically tag status as "Full Amount Payment" if the payment clears the remaining balance to 0 exactly
                                    final_status = status
                                    if (current_ref_remaining - disbursement_amount) <= 0:
                                        final_status = "Full Amount Payment"
                                        
                                    current_side_val = st.session_state.get("selected_side", "bride")
                                    insert_row("payments", {
                                        "wedding_id": st.session_state.wedding_id,
                                        "side": current_side_val if current_side_val != "both" else "common",
                                        "payee": chosen_vendor, 
                                        "category": selected_pay_cat,
                                        "amount": disbursement_amount, 
                                        "total_contract": total_contract_amount,
                                        "payment_date": payment_date.isoformat(), 
                                        "status": final_status,
                                        "notes": notes_trail
                                    })
                                    st.success("Transaction logged successfully.")
                                    st.rerun()
            else:
                st.warning(f"⚠️ No vendors found under **{selected_pay_cat}**.")
                st.info("💡 **Action Required:** Please go to the **📞 Vendors** page from the sidebar menu, add a vendor under this exact category first, and then return here to log payments.")

        with col_summary:
            st.markdown("#### 📊 Financial Audit & Balance")
            
            # Robust case-insensitive planned budget lookup
            planned_cat_budget = 0.0
            if budget_rows:
                for b in budget_rows:
                    b_cat = str(b.get("category", "")).strip().lower()
                    if b_cat == selected_pay_cat.strip().lower():
                        planned_cat_budget += float(b.get("planned", 0) or 0)
            
            # Simple, accurate math breakdown for this category
            total_cat_paid = 0.0
            total_advance_paid = 0.0
            total_partial_paid = 0.0
            total_contract_sum = 0.0
            cat_payments_df = pd.DataFrame()
            
            if all_payments:
                df_p = pd.DataFrame(all_payments)
                if "category" in df_p.columns:
                    df_p["clean_cat"] = df_p["category"].astype(str).str.strip().str.lower()
                    cat_payments_df = df_p[df_p["clean_cat"] == selected_pay_cat.strip().lower()]
                    
                    if not cat_payments_df.empty:
                        total_cat_paid = float(cat_payments_df["amount"].fillna(0).sum())
                        
                        if "total_contract" in df_p.columns:
                            total_contract_sum = float(cat_payments_df["total_contract"].fillna(0).max())
                        
                        if "status" in df_p.columns:
                            adv_df = cat_payments_df[cat_payments_df["status"].astype(str).str.contains("Advance", case=False, na=False)]
                            total_advance_paid = float(adv_df["amount"].fillna(0).sum()) if not adv_df.empty else 0.0
                            
                            part_df = cat_payments_df[cat_payments_df["status"].astype(str).str.contains("Partial", case=False, na=False)]
                            total_partial_paid = float(part_df["amount"].fillna(0).sum()) if not part_df.empty else 0.0
                            
                            # If subsequent payments cleared the balance and were tagged as Full Payment, allocate cleanly to partials
                            if not adv_df.empty and len(cat_payments_df) > 1 and total_partial_paid == 0.0:
                                total_partial_paid = total_cat_paid - total_advance_paid
            
            remaining_cat_due = max(0.0, total_contract_sum - total_cat_paid)
            
            # Render category metrics breakdown
            st.metric(f"Planned Budget ({selected_pay_cat})", f"₹{planned_cat_budget:,.0f}")
            st.metric(f"Total Contract Value", f"₹{total_contract_sum:,.0f}")
            st.metric(f"Total Advances Paid", f"₹{total_advance_paid:,.0f}")
            st.metric(f"Total Partials Paid", f"₹{total_partial_paid:,.0f}")
            st.metric(f"Total Disbursed So Far", f"₹{total_cat_paid:,.0f}")
            st.metric(f"Remaining Balance Due", f"₹{remaining_cat_due:,.0f}", delta=f"₹{planned_cat_budget - total_cat_paid:,.0f} vs Budget" if planned_cat_budget > 0 else "No Budget Set", delta_color="normal")

        st.markdown("---")
        st.markdown(f"#### 📜 Transaction History Trail — {selected_pay_cat}")
        
        if not cat_payments_df.empty:
            display_cols = [c for c in ["payee", "amount", "total_contract", "payment_date", "status", "notes"] if c in cat_payments_df.columns]
            st.dataframe(cat_payments_df[display_cols], use_container_width=True, hide_index=True)
            
            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
            if st.button(f"🗑️ Clear All Transactions for {selected_pay_cat}", type="secondary"):
                if is_configured():
                    client = get_client()
                    try:
                        client.table("payments").delete().eq("wedding_id", st.session_state.wedding_id).ilike("category", selected_pay_cat).execute()
                        st.success(f"Cleared all transaction records for {selected_pay_cat}.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error clearing records: {e}")
        else:
            st.info(f"No transaction records logged yet for category: **{selected_pay_cat}**.")

    with money_tab3:
        st.markdown("### 🚨 Vendor Dues & Budget Alerts")
        st.caption("Who still needs to be paid, and which budget categories are close to (or over) their limit.")
        dues_vendors = filter_by_side(safe_rows("vendors", 500))
        dues_payments = filter_by_side(safe_rows("payments", 1000))
        dues_budgets = filter_by_side(safe_rows("budgets", 500))
        dues_guests = filter_by_side(safe_rows("guests", 1000))

        balances = vendor_balances(dues_vendors, dues_payments)
        health = budget_health(dues_budgets, dues_payments)

        total_contracts = sum(b["contract"] for b in balances)
        total_paid = sum(b["paid"] for b in balances)
        total_balance = sum(b["balance"] for b in balances)
        total_spent = sum(row["spent"] for row in health)
        expected_guests = sum(to_int(g.get("pax"), 1) for g in dues_guests if str(g.get("rsvp") or "").strip().lower() != "no")

        d1, d2, d3, d4 = st.columns(4)
        d1.metric("📋 Total contracts", f"₹{total_contracts:,.0f}")
        d2.metric("✅ Paid so far", f"₹{total_paid:,.0f}")
        d3.metric("⏳ Still to pay", f"₹{total_balance:,.0f}")
        d4.metric("🍽️ Spend per expected guest", f"₹{total_spent / expected_guests:,.0f}" if expected_guests and total_spent else "—",
                  help="Money committed so far ÷ guests whose RSVP is not 'No'.")

        st.markdown("#### 💳 Vendor balances")
        if balances:
            status_icons = {"Balance due": "🟠 Balance due", "Settled": "✅ Settled",
                            "No payments logged": "⚪ No payments logged", "Contract amount missing": "⚠️ Contract amount missing"}
            vendor_table = pd.DataFrame([{
                "Vendor": b["vendor"], "Category": b["category"], "Contract": b["contract"],
                "Paid": b["paid"], "Balance": b["balance"], "Status": status_icons.get(b["status"], b["status"]),
            } for b in balances])
            money_cfg = {c: st.column_config.NumberColumn(c, format="₹%.0f") for c in ("Contract", "Paid", "Balance")}
            st.dataframe(vendor_table, use_container_width=True, hide_index=True, column_config=money_cfg)
            st.caption("Log advances and instalments in **Payments & Dues & History**; balances update automatically.")
        else:
            st.info("No vendors or payments yet. Add vendors on the **Vendors** page, then log payments here.")

        st.markdown("#### 📊 Budget health")
        if health:
            for row in health:
                if row["status"] == "over":
                    st.error(f"🔴 **{row['category']}** is over budget by ₹{-row['remaining']:,.0f}.")
                elif row["status"] == "near":
                    st.warning(f"🟠 **{row['category']}** has used {row['used_pct']:.0f}% — only ₹{row['remaining']:,.0f} left.")
                elif row["status"] == "no_budget":
                    st.info(f"⚪ **{row['category']}** has ₹{row['spent']:,.0f} spent but no planned budget set.")
            health_table = pd.DataFrame([{
                "Category": row["category"], "Planned": row["planned"], "Committed": row["committed"],
                "Paid": row["paid"], "Remaining": row["remaining"],
                "Used": f"{row['used_pct']:.0f}%" if row["used_pct"] is not None else "—",
            } for row in health])
            health_cfg = {c: st.column_config.NumberColumn(c, format="₹%.0f") for c in ("Planned", "Committed", "Paid", "Remaining")}
            st.dataframe(health_table, use_container_width=True, hide_index=True, column_config=health_cfg)
        else:
            st.info("No budget categories yet. Add planned amounts in the **Budget Ledger** tab.")
# ---------- Vendors ----------
elif page == "📞 Vendors":
    page_header("📞 Vendors", "Directory, contact sharing and printable contact sheet")
    
    vendor_tab1, vendor_tab2, vendor_tab3 = st.tabs(["📋 Vendors Directory & Management", "📱 Share Vendor Contact & vCard QR", "🖨️ Contact Sheet"])
    
    preset_vendor_categories = [
        "Venue", "Catering", "Decor", "Photography & Videography", 
        "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
        "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
    ]
    
    with vendor_tab1:
        st.markdown("#### ➕ Add New Vendor Contract")
        
        with st.form("vendor_form"):
            a, b, c = st.columns(3)
            vname = a.text_input("Vendor Name")
            vcat = b.selectbox("Category", preset_vendor_categories)
            
            # Country Code Dropdown & Phone Input Side-by-Side
            phone_col1, phone_col2 = c.columns([1.2, 2.2])
            country_code = phone_col1.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], key="add_vendor_cc")
            raw_vphone = phone_col2.text_input("Phone Number", placeholder="9876543210")
            
            d, e = st.columns(2)
            contact = d.text_input("Contact Person Name")
            notes = e.text_input("Contract Notes / Terms")
            
            if st.form_submit_button("➕ Save Vendor Contract"):
                full_phone = f"{country_code} {raw_vphone.strip()}" if raw_vphone.strip() else ""
                
                if not vname.strip():
                    st.error("⚠️ Vendor Name cannot be empty.")
                elif raw_vphone.strip() and not validate_phone_number(raw_vphone):
                    st.error("⚠️ Please enter a valid phone number (at least 10 digits).")
                elif is_configured():
                    existing_vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
                    name_exists = any(str(v.get("name", "")).strip().lower() == vname.strip().lower() for v in existing_vendors) if existing_vendors else False
                    
                    if name_exists:
                        st.error(f"⚠️ A vendor named '{vname}' already exists in your directory. Please use a unique name.")
                    else:
                        current_side_val = st.session_state.get("selected_side", "bride")
                        insert_row("vendors", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            "name": vname.strip(), "category": vcat, "phone": full_phone, "contact_person": contact, "notes": notes
                        })
                        st.success("Vendor added successfully.")
                        st.rerun()
                    
        vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
        if vendors:
            st.markdown("---")
            st.markdown("#### 📋 Booked Vendors Directory & Management")
            st.caption("Review your saved vendors, update their information, or delete records directly.")
            
            # Display each vendor in a structured row with Edit and Delete options
            for idx, v in enumerate(vendors):
                v_id = v.get("id")
                v_name = v.get("name", "Unnamed Vendor")
                v_cat = v.get("category", "General")
                v_phone = v.get("phone", "N/A")
                v_contact = v.get("contact_person", "N/A")
                v_notes = v.get("notes", "N/A")
                
                cols = st.columns([2, 1.5, 1.5, 1.5, 2, 0.9, 0.9])
                cols[0].markdown(f"**{v_name}**")
                cols[1].markdown(f"📂 `{v_cat}`")
                cols[2].markdown(f"📞 {v_phone}")
                cols[3].markdown(f"👤 {v_contact}")
                cols[4].markdown(f"📝 {v_notes}")
                
                # Edit Button Trigger
                edit_key = f"edit_toggle_{v_id}_{idx}"
                is_editing = cols[5].button("✏️ Edit", key=edit_key)
                
                # Delete Button Trigger
                with cols[6]:
                    if st.button("🗑️ Delete", key=f"del_vendor_{v_id}_{idx}", type="secondary"):
                        if is_configured() and v_id:
                            client = get_client()
                            try:
                                client.table("vendors").delete().eq("id", v_id).execute()
                                st.success(f"Deleted '{v_name}' successfully.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error deleting vendor: {e}")
                
                # Inline Update Form displayed if Edit is clicked
                if st.session_state.get(f"state_editing_{v_id}", False) or is_editing:
                    st.session_state[f"state_editing_{v_id}"] = True
                    
                    with st.form(f"update_vendor_form_{v_id}"):
                        st.markdown(f"##### Editing Details for: **{v_name}**")
                        u1, u2, u3 = st.columns(3)
                        up_name = u1.text_input("Vendor Name", value=v_name)
                        
                        old_cat = v_cat
                        cat_index = preset_vendor_categories.index(old_cat) if old_cat in preset_vendor_categories else 0
                        up_cat = u2.selectbox("Category", preset_vendor_categories, index=cat_index, key=f"up_cat_{v_id}")
                        
                        # Parse existing phone into country code and local number if possible for the edit form
                        existing_phone_parts = v_phone.split(" ", 1) if v_phone and v_phone != "N/A" else ["+91", ""]
                        default_cc = existing_phone_parts[0] if existing_phone_parts[0] in ["+91", "+1", "+44", "+971", "+61"] else "+91"
                        default_num = existing_phone_parts[1] if len(existing_phone_parts) > 1 else (v_phone if v_phone != "N/A" else "")
                        
                        up_cc_col, up_ph_col = u3.columns([1.2, 2.2])
                        up_cc = up_cc_col.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], index=["+91", "+1", "+44", "+971", "+61"].index(default_cc) if default_cc in ["+91", "+1", "+44", "+971", "+61"] else 0, key=f"up_cc_{v_id}")
                        up_phone_num = up_ph_col.text_input("Phone Number", value=default_num, key=f"up_ph_{v_id}")
                        
                        u4, u5 = st.columns(2)
                        up_contact = u4.text_input("Contact Person Name", value=v_contact if v_contact != "N/A" else "")
                        up_notes = u5.text_input("Contract Notes / Terms", value=v_notes if v_notes != "N/A" else "")
                        
                        sub_col1, sub_col2 = st.columns(2)
                        if sub_col1.form_submit_button("💾 Save Updates"):
                            final_up_phone = f"{up_cc} {up_phone_num.strip()}" if up_phone_num.strip() else ""
                            if up_phone_num.strip() and not validate_phone_number(up_phone_num):
                                st.error("⚠️ Please enter a valid phone number (at least 10 digits).")
                            elif is_configured() and v_id:
                                client = get_client()
                                try:
                                    client.table("vendors").update({
                                        "name": up_name.strip(),
                                        "category": up_cat,
                                        "phone": final_up_phone,
                                        "contact_person": up_contact,
                                        "notes": up_notes
                                    }).eq("id", v_id).execute()
                                    st.session_state[f"state_editing_{v_id}"] = False
                                    st.success("Vendor details updated successfully.")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error updating vendor: {e}")
                                    
                        if sub_col2.form_submit_button("❌ Cancel"):
                            st.session_state[f"state_editing_{v_id}"] = False
                            st.rerun()

                st.markdown("<hr style='margin: 5px 0px; opacity: 0.2;'>", unsafe_allow_html=True)
        else:
            st.info("No vendor profiles logged for this profile view yet.")

    with vendor_tab2:
        st.markdown("### 📱 Share Vendor Contact, QR & vCard File")
        st.caption("Select a category to view and choose from available vendors, then generate a scan-to-save QR code or downloadable `.vcf` file.")
        
        vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
        
        if vendors:
            df_v = pd.DataFrame(vendors)
            
            fc1, fc2 = st.columns(2)
            
            categories = ["All"] + list(df_v["category"].dropna().unique()) if "category" in df_v.columns else ["All"]
            selected_cat_filter = fc1.selectbox("Filter by Category", categories, key="vcard_cat_filter")
            
            filtered_v_df = df_v.copy()
            if selected_cat_filter != "All":
                filtered_v_df = filtered_v_df[filtered_v_df["category"] == selected_cat_filter]
                
            vendor_names = list(filtered_v_df["name"].dropna().unique()) if not filtered_v_df.empty else []
            selected_vendor_name = fc2.selectbox("Select Vendor from Category", vendor_names if vendor_names else ["No vendors found"], key="vcard_vendor_select")
            
            matched_row = filtered_v_df[filtered_v_df["name"] == selected_vendor_name]
            
            if not matched_row.empty and selected_vendor_name != "No vendors found":
                v_data = matched_row.iloc[0]
                def_name = str(v_data.get("name", "Vendor"))
                raw_full_phone = str(v_data.get("phone", ""))
                def_cat = str(v_data.get("category", "Vendor Service"))
                def_notes = str(v_data.get("notes", ""))
                def_contact = str(v_data.get("contact_person", ""))
                
                # Split country code and local number for vcard generation preview
                split_p = raw_full_phone.split(" ", 1) if raw_full_phone else ["+91", ""]
                vcard_cc = split_p[0] if split_p[0] in ["+91", "+1", "+44", "+971", "+61"] else "+91"
                vcard_num = split_p[1] if len(split_p) > 1 else raw_full_phone
                
                org_text = f"{def_cat} (Contact: {def_contact})" if def_contact else def_cat
            else:
                def_name, vcard_cc, vcard_num, org_text, def_notes = "", "+91", "", "", ""

            c_col1, c_col2 = st.columns(2)
            with c_col1:
                with st.form("vcard_generator_form"):
                    st.markdown("#### Confirm / Edit Contact Details")
                    full_name = st.text_input("Vendor / Contact Name", value=def_name)
                    
                    v_cc_col, v_ph_col = st.columns([1.2, 2.2])
                    gen_cc = v_cc_col.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], index=["+91", "+1", "+44", "+971", "+61"].index(vcard_cc) if vcard_cc in ["+91", "+1", "+44", "+971", "+61"] else 0, key="gen_vcard_cc")
                    phone_num_digits = v_ph_col.text_input("Phone Number", value=vcard_num)
                    
                    email_address = st.text_input("Email Address", placeholder="vendor@example.com")
                    org_name = st.text_input("Category / Organization", value=org_text)
                    
                    generate_vcard_btn = st.form_submit_button("📇 Refresh & Generate QR Options")

            with c_col2:
                final_phone_combined = f"{gen_cc} {phone_num_digits.strip()}" if phone_num_digits.strip() else ""
                
                if phone_num_digits.strip():
                    if not validate_phone_number(phone_num_digits):
                        st.error("⚠️ Invalid phone number format.")
                    else:
                        vcard_data = f"""BEGIN:VCARD
VERSION:3.0
FN:{full_name}
TEL;TYPE=CELL:{final_phone_combined}
EMAIL:{email_address}
ORG:{org_name}
END:VCARD"""
                        
                        import urllib.parse
                        import requests
                        
                        encoded_data = urllib.parse.quote(vcard_data)
                        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={encoded_data}"
                        
                        st.image(qr_url, caption=f"Scan to save contact: {full_name}", width=200)
                        
                        try:
                            response = requests.get(qr_url)
                            if response.status_code == 200:
                                st.download_button(
                                    label="📥 Download QR Code Image",
                                    data=response.content,
                                    file_name=f"QR_{full_name.replace(' ', '_')}.png",
                                    mime="image/png"
                                )
                        except Exception:
                            st.info("Direct image download unavailable. You can right-click the QR image above to save it.")

                        st.download_button(
                            label="📤 Download .vcf Contact File",
                            data=vcard_data,
                            file_name=f"{full_name.replace(' ', '_')}.vcf",
                            mime="text/vcard"
                        )
                else:
                    st.info("Please provide a valid phone number to generate options.")
        else:
            st.info("No vendor profiles found in the database. Please add vendors in the 'Vendors Directory' tab first.")

    with vendor_tab3:
        st.markdown("### 🖨️ Vendor Contact Sheet")
        st.caption("Everyone's number in one place — download it, print it, or send it to the family point-persons for the wedding day.")
        sheet_rows = vendor_contact_rows(filter_by_side(safe_rows("vendors", 500)))
        if sheet_rows:
            sheet_df = pd.DataFrame(sheet_rows).rename(columns={
                "category": "Category", "vendor": "Vendor", "contact_person": "Contact person",
                "phone": "Phone", "whatsapp": "WhatsApp",
            })
            st.dataframe(
                sheet_df, use_container_width=True, hide_index=True,
                column_config={"WhatsApp": st.column_config.LinkColumn("WhatsApp", display_text="💬 Chat")},
            )
            sheet_text = contact_sheet_text(name, sheet_rows)
            dl1, dl2 = st.columns(2)
            dl1.download_button("⬇️ Download as text (print / share)", sheet_text, file_name="vendor_contact_sheet.txt", mime="text/plain")
            dl2.download_button("⬇️ Download as CSV (Excel)", sheet_df.drop(columns=["WhatsApp"]).to_csv(index=False),
                                file_name="vendor_contact_sheet.csv", mime="text/csv")
            with st.expander("📋 Copy as WhatsApp message"):
                st.code(sheet_text, language=None)
                st.link_button("💬 Share on WhatsApp", f"https://wa.me/?text={urllib.parse.quote(sheet_text)}")
        else:
            st.info("No vendors saved yet. Add vendors in the 'Vendors Directory' tab and they'll appear here.")

# ---------- Personal Prep ----------
elif page == "💍 Personal Prep":
    page_header("💍 Personal Prep", "Bride & groom prep, jewellery and grooming trackers")
    
    current_side_val = st.session_state.get("selected_side", "both")
    
    # Conditionally build tabs based on selected side filter
    if current_side_val == "bride":
        tab_list = ["👰 Bride", "💎 Jewellery", "💆 Grooming"]
    elif current_side_val == "groom":
        tab_list = ["👨 Groom", "💎 Jewellery", "💆 Grooming"]
    else:
        tab_list = ["👨 Groom", "👰 Bride", "💎 Jewellery", "💆 Grooming"]
    tab_list.append("👗 Attire & Accessories")

    tabs = st.tabs(tab_list)
    with tabs[-1]:
        render_attire(
            rows_loader=lambda: filter_by_side(list_rows("attire", st.session_state.wedding_id, limit=2000)),
            insert_row=insert_row, update_row=update_row, delete_row=delete_row, is_configured=is_configured,
            side=current_side_val,
            event_names=[f["name"] for f in function_rows() if f["name"]],
            wedding_id=st.session_state.wedding_id,
        )
    
    # Map tabs correctly based on active list
    if current_side_val == "bride":
        tab_groom = None
        tab_bride = tabs[0]
        tab_jewellery = tabs[1]
        tab_grooming = tabs[2]
    elif current_side_val == "groom":
        tab_groom = tabs[0]
        tab_bride = None
        tab_jewellery = tabs[1]
        tab_grooming = tabs[2]
    else:
        tab_groom = tabs[0]
        tab_bride = tabs[1]
        tab_jewellery = tabs[2]
        tab_grooming = tabs[3]
        
    if tab_groom:
        with tab_groom:
            st.markdown("### 👨 Groom Side Todo List & Remarks")
            groom_tasks = [t for t in list_rows("tasks", st.session_state.wedding_id, limit=200) if str(t.get("side","")).lower() == "groom" and t.get("title")]
            
            groom_suggestions = [
                "Finalize Sherwani / Suit fitting",
                "Select Safa and Kilangi",
                "Book Sehra / Groom Accessories",
                "Coordinate Joota Chupai arrangements",
                "Finalize Groom Entry songs / Dhol booking",
                "Complete Bachelor Party planning",
                "Buy Wedding Band / Rings"
            ]
            
            selected_g_suggestion = st.selectbox("💡 Quick Suggestion Template", ["-- Select from suggestions or type below --"] + groom_suggestions, key="g_sugg")
            default_g_title = selected_g_suggestion if selected_g_suggestion != "-- Select from suggestions or type below --" else ""

            with st.form("quick_groom_task"):
                q_cols = st.columns([2.5, 1.5, 1])
                new_gt_title = q_cols[0].text_input("Groom Todo Task", value=default_g_title, placeholder="e.g., Finalize Sherwani fitting")
                new_gt_date = q_cols[1].date_input("Due Date", value=date.today())
                if q_cols[2].form_submit_button("➕ Add Todo"):
                    if is_configured() and new_gt_title:
                        insert_row("tasks", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": "groom",
                            "title": new_gt_title,
                            "due_date": new_gt_date.isoformat(),
                            "priority": "Medium",
                            "owner": "Groom",
                            "category": "General",
                            "status": "Not Started"
                        })
                        st.success("Todo added!")
                        st.rerun()
                        
            st.markdown("---")
            if groom_tasks:
                groom_table_data = []
                for gt in groom_tasks:
                    is_done = str(gt.get('status', '')).lower() == "done"
                    groom_table_data.append({
                        "Done": is_done,
                        "Task": gt.get('title', ''),
                        "Due Date": str(gt.get('due_date', 'TBD'))[:10],
                        "Remarks": gt.get('category', 'General'),
                        "Delete": False,
                        "ID": gt.get('id')
                    })
                
                edited_groom_df = st.data_editor(
                    pd.DataFrame(groom_table_data)[["Done", "Task", "Due Date", "Remarks", "Delete"]],
                    use_container_width=True,
                    hide_index=True,
                    key="groom_todos_editor"
                )
                
                if st.button("💾 Save Table Changes", key="save_groom_table"):
                    if is_configured():
                        for idx, row in edited_groom_df.iterrows():
                            task_id = groom_table_data[idx]["ID"]
                            if row["Delete"]:
                                delete_row("tasks", task_id)
                            else:
                                new_status_val = "Done" if row["Done"] else "Not Started"
                                update_row("tasks", task_id, {
                                    "title": row["Task"],
                                    "due_date": row["Due Date"],
                                    "category": row["Remarks"],
                                    "status": new_status_val
                                })
                        st.success("Groom todos updated successfully!")
                        st.rerun()
            else:
                st.info("No groom todos found yet.")
            
    if tab_bride:
        with tab_bride:
            st.markdown("### 👰 Bride Side Todo List & Remarks")
            bride_tasks = [t for t in list_rows("tasks", st.session_state.wedding_id, limit=200) if str(t.get("side","")).lower() == "bride" and t.get("title")]
            
            bride_suggestions = [
                "Bridal Lehenga final fitting & alterations",
                "Bridal Jewellery matching & final pickup",
                "Mehendi design & artist final confirmation",
                "Makeup artist trial session (Bridal)",
                "Chooda and Kalire shopping / selection",
                "Bridal footwear comfort check & break-in",
                "Emergency bridal kit preparation"
            ]
            
            selected_b_suggestion = st.selectbox("💡 Quick Suggestion Template", ["-- Select from suggestions or type below --"] + bride_suggestions, key="b_sugg")
            default_b_title = selected_b_suggestion if selected_b_suggestion != "-- Select from suggestions or type below --" else ""

            with st.form("quick_bride_task"):
                bq_cols = st.columns([2.5, 1.5, 1])
                new_bt_title = bq_cols[0].text_input("Bride Todo Task", value=default_b_title, placeholder="e.g., Bridal lehenga blouse trial")
                new_bt_date = bq_cols[1].date_input("Due Date", value=date.today(), key="b_due")
                if bq_cols[2].form_submit_button("➕ Add Todo"):
                    if is_configured() and new_bt_title:
                        insert_row("tasks", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": "bride",
                            "title": new_bt_title,
                            "due_date": new_bt_date.isoformat(),
                            "priority": "Medium",
                            "owner": "Bride",
                            "category": "General",
                            "status": "Not Started"
                        })
                        st.success("Todo added!")
                        st.rerun()
                        
            st.markdown("---")
            if bride_tasks:
                bride_table_data = []
                for bt in bride_tasks:
                    is_b_done = str(bt.get('status', '')).lower() == "done"
                    bride_table_data.append({
                        "Done": is_b_done,
                        "Task": bt.get('title', ''),
                        "Due Date": str(bt.get('due_date', 'TBD'))[:10],
                        "Remarks": bt.get('category', 'General'),
                        "Delete": False,
                        "ID": bt.get('id')
                    })
                
                edited_bride_df = st.data_editor(
                    pd.DataFrame(bride_table_data)[["Done", "Task", "Due Date", "Remarks", "Delete"]],
                    use_container_width=True,
                    hide_index=True,
                    key="bride_todos_editor"
                )
                
                if st.button("💾 Save Table Changes", key="save_bride_table"):
                    if is_configured():
                        for idx, row in edited_bride_df.iterrows():
                            task_id = bride_table_data[idx]["ID"]
                            if row["Delete"]:
                                delete_row("tasks", task_id)
                            else:
                                new_b_status_val = "Done" if row["Done"] else "Not Started"
                                update_row("tasks", task_id, {
                                    "title": row["Task"],
                                    "due_date": row["Due Date"],
                                    "category": row["Remarks"],
                                    "status": new_b_status_val
                                })
                        st.success("Bride todos updated successfully!")
                        st.rerun()
            else:
                st.info("No bride todos found yet.")
            
    with tab_jewellery:
        st.markdown("### 💎 Heirloom & Jewellery Inventory Tracker")
        
        jewellery_suggestions = [
            "Traditional Gold Mangalsutra",
            "Antique Polki Necklace Set",
            "Diamond Engagement Ring",
            "Gold Bangles / Kangan",
            "Jhumkas / Ear Rings",
            "Maang Tikka / Matha Patti",
            "Groom Gold Chain / Bracelet",
            "Nath (Bridal Nose Ring)",
            "Chooda and Kalire",
            "Thushi / Maharashtrian Necklace",
            "Mohanmal / Kolhapuri Saaj",
            "Bangles & Patli",
            "Groom Pearl Mala (Moti Mala)",
            "Sarpech / Kalangi for Safa",
            "Bajubandh / Armlet",
            "Payal / Anklets",
            "Toe Rings / Bichhiya"
        ]
        
        selected_jewel_suggestion = st.selectbox("💡 Quick Jewellery Suggestion", ["-- Select from suggestions or type below --"] + jewellery_suggestions, key="jewel_sugg")
        default_jewel_item = selected_jewel_suggestion if selected_jewel_suggestion != "-- Select from suggestions or type below --" else ""

        with st.form("jewellery_form"):
            item = st.text_input("Jewellery Item Name", value=default_jewel_item, placeholder="e.g., Traditional Gold Mangalsutra")
            qty_cols = st.columns(2)
            qty = qty_cols[0].number_input("Quantity", min_value=1, step=1, value=1)
            notes = qty_cols[1].text_input("Locker / Custodian Notes", placeholder="e.g., Bank Locker #42")
            
            if st.form_submit_button("➕ Add Jewellery Item"):
                if is_configured() and item:
                    target_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
                    insert_row("jewellery", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": target_side,
                        "item": item,
                        "quantity": qty,
                        "notes": notes
                    })
                    st.success("Jewellery added successfully!")
                    st.rerun()
                    
        st.markdown("---")
        jewellery = filter_by_side(list_rows("jewellery", st.session_state.wedding_id, limit=500))
        if jewellery:
            jewellery_table_data = []
            for j in jewellery:
                jewellery_table_data.append({
                    "Item": j.get('item', ''),
                    "Qty": j.get('quantity', 1),
                    "Remarks / Locker": j.get('notes', ''),
                    "Delete": False,
                    "ID": j.get('id')
                })
            
            edited_jewellery_df = st.data_editor(
                pd.DataFrame(jewellery_table_data)[["Item", "Qty", "Remarks / Locker", "Delete"]],
                use_container_width=True,
                hide_index=True,
                key="jewellery_table_editor"
            )
            
            if st.button("💾 Save Jewellery Changes", key="save_jewellery_table"):
                if is_configured():
                    for idx, row in edited_jewellery_df.iterrows():
                        jewel_id = jewellery_table_data[idx]["ID"]
                        if row["Delete"]:
                            delete_row("jewellery", jewel_id)
                        else:
                            update_row("jewellery", jewel_id, {
                                "item": row["Item"],
                                "quantity": int(row["Qty"]),
                                "notes": row["Remarks / Locker"]
                            })
                    st.success("Jewellery inventory updated successfully!")
                    st.rerun()
        else:
            st.info("No jewellery items logged yet.")
            
    with tab_grooming:
        st.markdown("### 💆 Grooming, Skincare & Salon Trials Schedule")
        
        grooming_suggestions = [
            "Pre-wedding Bridal Facial & Cleanup",
            "Haircut & Beard Styling Session",
            "Bridal Makeup Trial",
            "Full Body Waxing & Polishing",
            "Hair Spa & Scalp Treatment",
            "Manicure & Pedicure Session",
            "Skin Brightening / Glow Treatment",
            "Sangeet / Reception Hairstyle Trial"
        ]
        
        selected_grooming_suggestion = st.selectbox("💡 Quick Grooming Suggestion", ["-- Select from suggestions or type below --"] + grooming_suggestions, key="grooming_sugg")
        default_grooming_treatment = selected_grooming_suggestion if selected_grooming_suggestion != "-- Select from suggestions or type below --" else ""

        with st.form("grooming_form"):
            gc_cols = st.columns(3)
            scheduled_date = gc_cols[0].date_input("Scheduled Date", value=date.today())
            scheduled_time = gc_cols[1].time_input("Appointment Time", value=datetime.now().time())
            treatment = gc_cols[2].text_input("Treatment / Activity Name", value=default_grooming_treatment, placeholder="e.g., Bridal facial")
            
            salon_notes = st.text_input("Salon Name & Instructions", placeholder="e.g., Jawed Habib Salon, Koregaon Park")
            
            if st.form_submit_button("➕ Schedule Grooming Event"):
                if is_configured() and treatment:
                    target_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
                    
                    # Combine date, time, and instructions cleanly into notes
                    time_str = scheduled_time.strftime("%I:%M %p")
                    combined_notes = f"📅 {scheduled_date.isoformat()} at {time_str} | Treatment: {treatment} | {salon_notes}".strip(" |")
                    
                    insert_row("grooming", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": target_side,
                        "notes": combined_notes
                    })
                    st.success("Grooming appointment with time added!")
                    st.rerun()
                    
        st.markdown("---")
        grooming = filter_by_side(list_rows("grooming", st.session_state.wedding_id, limit=500))
        if grooming:
            grooming_table_data = []
            for g in grooming:
                grooming_table_data.append({
                    "Salon & Schedule Details": g.get('notes', g.get('description', '')),
                    "Delete": False,
                    "ID": g.get('id')
                })
            
            edited_grooming_df = st.data_editor(
                pd.DataFrame(grooming_table_data)[["Salon & Schedule Details", "Delete"]],
                use_container_width=True,
                hide_index=True,
                key="grooming_table_editor"
            )
            
            if st.button("💾 Save Grooming Changes", key="save_grooming_table"):
                if is_configured():
                    for idx, row in edited_grooming_df.iterrows():
                        groom_id = grooming_table_data[idx]["ID"]
                        if row["Delete"]:
                            delete_row("grooming", groom_id)
                    st.success("Grooming schedule updated successfully!")
                    st.rerun()
        else:
            st.info("No grooming or salon sessions scheduled yet.")
# ---------- Rituals ----------
elif page == "🪔 Rituals":
    page_header("🪔 Rituals", "Rituals, samagri tracker and Guruji coordination")
    tab1, tab2 = st.tabs(["🪔 Rituals & Samagri Tracker", "🕉️ Guruji & Pandit Coordination"])
    
    with tab1:
        st.markdown("### Ceremony & Puja Samagri Checklist")
        
        ritual_suggestions = [
            "Sakhar Puda (Engagement)",
            "Kelvan / Devdakshina",
            "Simant Puja (Welcome Ceremony)",
            "Dev Devak & Gauri Har Puja",
            "Halad Chadavane (Haldi)",
            "Mangalashtak & Wedding Ceremony",
            "Satyanarayan Mahapuja",
            "Reception / Post-Wedding Party"
        ]
        
        all_samagri_suggestions = [
            "Coconut (Shreephal)", "Betel Nuts (Supari)", "Betel Leaves (Paan)",
            "Haldi (Turmeric Powder)", "Kumkum / Astha", "Akshata (Colored Rice)",
            "Mango Leaves Toran", "Flower Garlands", "Camphor (Kapoor)",
            "Incense Sticks (Agarbatti)", "Ghee & Cotton Wicks", "Panchamrut Ingredients"
        ]
        
        existing_rituals = filter_by_side(list_rows("rituals", st.session_state.wedding_id, limit=500))
        added_ceremony_names = set()
        
        for r in existing_rituals:
            raw_n = r.get('notes') or ''
            if "Ceremony:" in raw_n:
                for p in raw_n.split("||"):
                    if "Ceremony:" in p:
                        added_ceremony_names.add(p.replace("Ceremony:", "").strip().lower())
                        
        available_ritual_suggestions = [s for s in ritual_suggestions if s.split("(")[0].strip().lower() not in added_ceremony_names]
        
        selected_ritual_sugg = st.selectbox(
            "💡 Quick Ceremony Template", 
            ["-- Select a traditional ritual or type below --"] + available_ritual_suggestions, 
            key="ritual_sugg"
        )
        default_ritual_name = selected_ritual_sugg if selected_ritual_sugg != "-- Select a traditional ritual or type below --" else ""

        with st.form("ritual_form"):
            ritual = st.text_input("Ritual / Ceremony Name", value=default_ritual_name, placeholder="e.g., Halad Chadavane")
            
            st.markdown("##### 🛒 Select or Add Required Samagri Items")
            selected_samagri = st.multiselect("Common Puja Items", all_samagri_suggestions, default=[])
            custom_samagri = st.text_input("Additional Custom Items (comma separated)", placeholder="e.g., Silk vastra, Silver coin, specific sweets")
            
            additional_notes = st.text_input("Muhurat / Location & Extra Notes", placeholder="e.g., Auspicious time: 10:30 AM at Banquet Hall")
            
            if st.form_submit_button("➕ Add Ritual & Samagri List"):
                if is_configured() and ritual:
                    clean_input_ritual = ritual.split("(")[0].strip().lower()
                    is_duplicate = any(clean_input_ritual in existing_name for existing_name in added_ceremony_names)
                    
                    if is_duplicate:
                        st.error(f"⚠️ '{ritual}' has already been added! You can edit it from the list below instead.")
                    else:
                        current_side_val = st.session_state.get("selected_side", "bride")
                        
                        all_items = selected_samagri.copy()
                        if custom_samagri:
                            all_items.extend([i.strip() for i in custom_samagri.split(",") if i.strip()])
                        
                        samagri_str = " | ".join(all_items) if all_items else "None specified"
                        combined_notes = f"Ceremony: {ritual} || Samagri Items: {samagri_str} || Notes: {additional_notes}".strip(" ||")
                        
                        insert_row("rituals", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            "notes": combined_notes
                        })
                        st.success("Ritual and Samagri checklist added successfully!")
                        st.rerun()
                    
        st.markdown("---")
        if existing_rituals:
            for r in existing_rituals:
                raw_notes = r.get('notes') or ''
                r_id = r.get('id')
                
                ceremony_name = "Ceremony"
                samagri_items = []
                extra_notes = ""
                
                if "Ceremony:" in raw_notes:
                    parts = raw_notes.split("||")
                    for p in parts:
                        if "Ceremony:" in p:
                            ceremony_name = p.replace("Ceremony:", "").strip()
                        elif "Samagri Items:" in p:
                            s_text = p.replace("Samagri Items:", "").strip()
                            samagri_items = [item.strip() for item in s_text.split("|") if item.strip()]
                        elif "Notes:" in p:
                            extra_notes = p.replace("Notes:", "").strip()
                else:
                    ceremony_name = raw_notes[:40]
                    samagri_items = [raw_notes]

                with st.expander(f"🪔 {ceremony_name}", expanded=False):
                    if samagri_items:
                        st.markdown("**🛒 Required Samagri:**")
                        for item in samagri_items:
                            st.markdown(f"* {item}")
                    if extra_notes:
                        st.markdown(f"**📝 Notes / Muhurat:** {extra_notes}")
                    
                    st.markdown("---")
                    st.markdown("###### ✏️ Edit Ceremony Details")
                    with st.form(key=f"edit_ritual_form_{r_id}"):
                        edit_ceremony = st.text_input("Ceremony Name", value=ceremony_name, key=f"edit_c_name_{r_id}")
                        
                        default_selected = [i for i in samagri_items if i in all_samagri_suggestions]
                        edit_samagri = st.multiselect("Select Samagri Items", all_samagri_suggestions, default=default_selected, key=f"edit_samagri_{r_id}")
                        
                        other_customs = [i for i in samagri_items if i not in all_samagri_suggestions]
                        edit_custom = st.text_input("Additional Custom Items (comma separated)", value=", ".join(other_customs), key=f"edit_custom_{r_id}")
                        
                        edit_notes = st.text_input("Notes / Muhurat", value=extra_notes, key=f"edit_notes_{r_id}")
                        
                        col_save, col_del = st.columns(2)
                        is_updated = col_save.form_submit_button("💾 Update Ceremony")
                        is_deleted = col_del.form_submit_button("🗑️ Delete Ceremony")
                        
                        if is_updated:
                            if is_configured() and edit_ceremony:
                                final_items = edit_samagri.copy()
                                if edit_custom:
                                    final_items.extend([i.strip() for i in edit_custom.split(",") if i.strip()])
                                
                                new_samagri_str = " | ".join(final_items) if final_items else "None specified"
                                new_combined_notes = f"Ceremony: {edit_ceremony} || Samagri Items: {new_samagri_str} || Notes: {edit_notes}".strip(" ||")
                                
                                update_row("rituals", r_id, {"notes": new_combined_notes})
                                st.success("Ritual updated successfully!")
                                st.rerun()
                                
                        if is_deleted:
                            if is_configured():
                                delete_row("rituals", r_id)
                                st.success("Ritual deleted!")
                                st.rerun()
        else:
            st.info("No rituals logged yet. Use the form above to plan your ceremonies and track required items.")

    with tab2:
        st.markdown("### Guruji / Pandit Ji Directory & Dakshina")
        
        with st.form("guruji_form"):
            gc_cols = st.columns(3)
            guru = gc_cols[0].text_input("Guruji Name", placeholder="e.g., Joshi Guruji")
            phone = gc_cols[1].text_input("Phone Number (Digits only)", placeholder="e.g., 9876543210")
            fee = gc_cols[2].number_input("Dakshina / Fee (₹)", min_value=0.0, step=500.0, format="%.2f")
            
            notes = st.text_input("Logistics Notes", placeholder="e.g., Samagri list provided, transport required")
            
            if st.form_submit_button("➕ Save Guruji"):
                phone_clean = ''.join(filter(str.isdigit, phone))
                if not guru:
                    st.error("Please enter Guruji's name.")
                elif not phone_clean or len(phone_clean) < 10:
                    st.error("⚠️ Invalid phone number! Please enter a valid phone number with at least 10 digits.")
                else:
                    if is_configured():
                        combined_guruji_data = f"Guruji: {guru} || Phone: {phone} || Dakshina/Fee: ₹{fee:,.2f} || Notes: {notes}".strip(" ||")
                        current_side_val = st.session_state.get("selected_side", "bride")
                        
                        insert_row("guruji", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            "notes": combined_guruji_data
                        })
                        st.success("Guruji saved successfully!")
                        st.rerun()
                    
        st.markdown("---")
        guruji = filter_by_side(list_rows("guruji", st.session_state.wedding_id, limit=100))
        
        if guruji:
            for g in guruji:
                raw_g_notes = g.get('notes') or ''
                g_id = g.get('id')
                
                g_name = "Guruji"
                g_phone = "N/A"
                g_fee = "N/A"
                g_notes = ""
                
                if "Guruji:" in raw_g_notes:
                    g_parts = raw_g_notes.split("||")
                    for gp in g_parts:
                        if "Guruji:" in gp:
                            g_name = gp.replace("Guruji:", "").strip()
                        elif "Phone:" in gp:
                            g_phone = gp.replace("Phone:", "").strip()
                        elif "Dakshina/Fee:" in gp:
                            g_fee = gp.replace("Dakshina/Fee:", "").strip()
                        elif "Notes:" in gp:
                            g_notes = gp.replace("Notes:", "").strip()
                else:
                    g_name = raw_g_notes[:40] if raw_g_notes else "Guruji"

                with st.expander(f"🕉️ {g_name} ({'🔒' if IS_PUBLIC else g_fee})", expanded=False):
                    with st.form(key=f"edit_guruji_form_{g_id}"):
                        eg_guru = st.text_input("Guruji Name", value=g_name, key=f"eg_guru_{g_id}")
                        eg_phone = st.text_input("Phone Number", value=g_phone, key=f"eg_phone_{g_id}")
                        eg_fee_str = st.text_input("Dakshina / Fee", value=("🔒 Login to view" if IS_PUBLIC else g_fee), disabled=IS_PUBLIC, key=f"eg_fee_{g_id}")
                        eg_notes = st.text_input("Notes", value=g_notes, key=f"eg_notes_{g_id}")
                        
                        eg_save, eg_del = st.columns(2)
                        is_g_updated = eg_save.form_submit_button("💾 Update Guruji")
                        is_g_deleted = eg_del.form_submit_button("🗑️ Remove Guruji")
                        
                        if is_g_updated:
                            phone_digits = ''.join(filter(str.isdigit, eg_phone))
                            if not phone_digits or len(phone_digits) < 10:
                                st.error("⚠️ Invalid phone number! Must be at least 10 digits.")
                            else:
                                if is_configured():
                                    new_combined_guruji = f"Guruji: {eg_guru} || Phone: {eg_phone} || Dakshina/Fee: {eg_fee_str} || Notes: {eg_notes}".strip(" ||")
                                    update_row("guruji", g_id, {"notes": new_combined_guruji})
                                    st.success("Guruji details updated successfully!")
                                    st.rerun()
                                    
                        if is_g_deleted:
                            if is_configured():
                                delete_row("guruji", g_id)
                                st.success("Guruji removed!")
                                st.rerun()
        else:
            st.info("No Guruji or priest details added yet.")

# ---------- Logistics ----------
elif page == "🎪 Logistics":
    page_header("🎪 Logistics", "Venue, tent, decoration, transport and day-of essentials")
    
    # Pre-configured intelligent category-wise suggestions for wedding logistics
    logistics_templates = {
        "Tent & Setup": [
            "Main Mandap Structure & Setup",
            "Weatherproofing / Waterproof Tent Cover",
            "Stage Backdrop & Seating Sofa for Couple",
            "Dining Area Tables & Chair Arrangements",
            "Green Rooms / Changing Rooms for Bride & Groom",
            "Power Generators & Backup Lighting"
        ],
        "Decoration & Lighting": [
            "Entrance Floral Arch & Rangoli Setup",
            "Warm Fairy Lights & Canopy Ceiling Drapes",
            "Traditional Samai Lamps & Flower Pathways",
            "Photo Booth Backdrop with Props",
            "Mandap Floral Pillar Arrangements"
        ],
        "Transport & Parking": [
            "Vintage Car / Luxury Car for Groom's Entry",
            "Bus / Cab Coordination for Outstation Guests",
            "Airport Pickup & Drop Schedule",
            "Valet Parking Signage & Attendants",
            "Dedicated Parking Space Marking"
        ],
        "Welcome Desk & Hospitality": [
            "Welcome Hamper / Swag Bags for Guests",
            "Traditional Welcome Drinks Counter",
            "Rose Water & Ittar Sprayer at Entrance",
            "Guest Directory & Sign-in Book",
            "Umbrellas & Sunshades at Gate"
        ],
        "Gifts & Favors (Return Gifts)": [
            "Silver Coins / Kinds for Close Relatives",
            "Traditional Thamboolam Bags (Coconut, Supari, Paan)",
            "Return Gift Boxes for Guests",
            "Haldi/Mehendi Giveaway Favors",
            "Kids Return Activity Kits"
        ],
        "Emergency Kit & Utilities": [
            "First Aid Box & Basic Medications (Painkillers, Antacids, Band-Aids)",
            "Safety Pins, Bitch Pins, & Sewing Kit for Wardrobe Malfunctions",
            "Tissue Papers, Wet Wipes, & Hand Sanitizers",
            "Mobile Phone Charging Station & Multi-pin Cables",
            "Umbrellas & Extra Slippers / Flip-flops"
        ]
    }

    with st.form("logistics_form"):
        st.markdown("### ➕ Add Logistics / Event Item")
        cat_cols = st.columns(2)
        category = cat_cols[0].selectbox(
            "Category", 
            ["Tent & Setup", "Decoration & Lighting", "Transport & Parking", "Welcome Desk & Hospitality", "Gifts & Favors (Return Gifts)", "Emergency Kit & Utilities", "Custom"]
        )
        
        available_item_suggestions = logistics_templates.get(category, [])
        selected_item_sugg = cat_cols[1].selectbox(
            "💡 Quick Suggestion (Optional)", 
            ["-- Select suggestion or type custom below --"] + available_item_suggestions
        )
        
        default_item_name = selected_item_sugg if selected_item_sugg != "-- Select suggestion or type custom below --" else ""

        item = st.text_input("Item / Requirement Name", value=default_item_name, placeholder="e.g., Entrance Floral Arch")
        
        det_cols = st.columns(3)
        owner = det_cols[0].text_input("Responsible Person / Vendor", placeholder="e.g., Sharma Decorators")
        status = det_cols[1].selectbox("Status", ["Planned", "Booked / Confirmed", "In Progress", "Done"])
        cost = det_cols[2].number_input("Estimated Cost (₹)", min_value=0.0, step=1000.0, format="%.2f")
        
        notes = st.text_input("Logistics Notes / Venue Details", placeholder="e.g., Delivery required by 6:00 AM before guest arrival")
        
        if st.form_submit_button("➕ Save Logistics Item"):
            if is_configured() and item:
                current_side_val = st.session_state.get("selected_side", "bride")
                
                # Pack ALL details into the single 'notes' column
                combined_logistics_notes = f"Category: {category} || Item: {item} || Owner: {owner} || Status: {status} || Cost: ₹{cost:,.2f} || Notes: {notes}".strip(" ||")
                
                insert_row("logistics", {
                    "wedding_id": st.session_state.wedding_id,
                    "side": current_side_val if current_side_val != "both" else "common",
                    "notes": combined_logistics_notes
                })
                st.success("Logistics item added successfully!")
                st.rerun()

    st.markdown("---")
    st.markdown("### 📋 Logistics & Venue Checklist Directory")
    
    logistics = filter_by_side(list_rows("logistics", st.session_state.wedding_id, limit=500))
    
    if logistics:
        table_data = []
        for l in logistics:
            l_id = l.get('id')
            raw_l_notes = l.get('notes') or ''
            
            parsed_category = "General"
            parsed_item = "Unnamed Item"
            parsed_owner = ""
            parsed_status = "Planned"
            parsed_cost = "₹0.00"
            parsed_notes = ""
            
            # Unpack the fields from the single notes column
            if "||" in raw_l_notes or ":" in raw_l_notes:
                l_parts = raw_l_notes.split("||")
                for lp in l_parts:
                    lp_stripped = lp.strip()
                    if lp_stripped.startswith("Category:"):
                        parsed_category = lp_stripped.replace("Category:", "").strip()
                    elif lp_stripped.startswith("Item:"):
                        parsed_item = lp_stripped.replace("Item:", "").strip()
                    elif lp_stripped.startswith("Owner:"):
                        parsed_owner = lp_stripped.replace("Owner:", "").strip()
                    elif lp_stripped.startswith("Status:"):
                        parsed_status = lp_stripped.replace("Status:", "").strip()
                    elif lp_stripped.startswith("Cost:"):
                        parsed_cost = lp_stripped.replace("Cost:", "").strip()
                    elif lp_stripped.startswith("Notes:"):
                        parsed_notes = lp_stripped.replace("Notes:", "").strip()
            else:
                # Fallback for old simple text data
                parsed_item = raw_l_notes[:50]
            
            table_data.append({
                "Category": parsed_category,
                "Item / Requirement": parsed_item,
                "Responsible Person": parsed_owner,
                "Status": parsed_status,
                "Est. Cost": ("🔒 Login to view" if IS_PUBLIC else parsed_cost),
                "Notes": parsed_notes,
                "Delete": False,
                "ID": l_id
            })
        
        edited_logistics_df = st.data_editor(
            pd.DataFrame(table_data)[["Category", "Item / Requirement", "Responsible Person", "Status", "Est. Cost", "Notes", "Delete"]],
            use_container_width=True,
            hide_index=True,
            key="logistics_table_editor"
        )
        
        if st.button("💾 Save Logistics Updates", key="save_logistics_table"):
            if is_configured():
                for idx, row in edited_logistics_df.iterrows():
                    l_id = table_data[idx]["ID"]
                    if row["Delete"]:
                        delete_row("logistics", l_id)
                    else:
                        updated_cat = row["Category"]
                        updated_item = row["Item / Requirement"]
                        updated_owner = row["Responsible Person"]
                        updated_status = row["Status"]
                        updated_cost = row["Est. Cost"]
                        updated_notes_text = row["Notes"]
                        
                        # Re-pack it exactly as we saved it
                        new_notes_string = f"Category: {updated_cat} || Item: {updated_item} || Owner: {updated_owner} || Status: {updated_status} || Cost: {updated_cost} || Notes: {updated_notes_text}".strip(" ||")
                        
                        update_row("logistics", l_id, {
                            "notes": new_notes_string
                        })
                st.success("Logistics updated successfully!")
                st.rerun()
    else:
        st.info("No logistics or venue items added yet. Use the form above to build your plan.")

# ---------- Info, Stays & Memories ----------
elif page == "📋 Info, Stays & Memories":
    page_header("📋 Info, Stays & Memories", "Hotels, travel, emergency contacts and album links")
    
    tab_hub, tab_trans, tab_contacts, tab_mem = st.tabs([
        "🏨 Hotels & Venues", 
        "🚗 Travel & Parking", 
        "📞 Emergency & Helplines",
        "📸 Media & Album Links"
    ])
    
    with tab_hub:
        st.markdown("### 🏨 Hotels & Venue Directory")
        st.markdown("Keep all important hotel addresses, room allocation lists, and Google Maps location links handy for family and outstation guests.")
        
        with st.form("hotel_form"):
            h_cols = st.columns(2)
            hotel_name = h_cols[0].text_input("Hotel / Accommodation Name", placeholder="e.g., Hotel Sheraton Grand")
            map_link = h_cols[1].text_input("Google Maps Location Link", placeholder="https://maps.app.goo.gl/...")
            
            loc_cols = st.columns(2)
            contact_person = loc_cols[0].text_input("Hotel Contact / Desk Manager", placeholder="e.g., Manager Mr. Kulkarni")
            contact_number = loc_cols[1].text_input("Contact Number", placeholder="e.g., 9876543210")
            
            hotel_notes = st.text_input("Room Details / Check-in Info", placeholder="e.g., Check-in at 12 PM, Rooms 201-210 booked for family")
            
            if st.form_submit_button("➕ Save Hotel / Venue Details"):
                if is_configured() and hotel_name:
                    clean_contact_num = contact_number.strip()
                    if clean_contact_num:
                        digits_only = "".join([c for c in clean_contact_num if c.isdigit()])
                        if not digits_only or len(digits_only) != len(clean_contact_num) or not (7 <= len(digits_only) <= 15):
                            st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                            st.stop()

                    current_side_val = st.session_state.get("selected_side", "bride")
                    
                    combined_hotel_notes = f"RecordType: Hotel || HotelName: {hotel_name} || MapURL: {map_link} || ContactPerson: {contact_person} || ContactNumber: {contact_number} || Notes: {hotel_notes}".strip(" ||")
                    
                    insert_row("photography", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": current_side_val if current_side_val != "both" else "common",
                        "notes": combined_hotel_notes
                    })
                    st.success("Hotel and venue information saved successfully!")
                    st.rerun()
                    
        st.markdown("---")
        st.markdown("### 📍 Saved Hotels & Venue Directory")
        
        all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
        hotels = [r for r in all_records if "RecordType: Hotel" in (r.get('notes') or '') or "HotelName:" in (r.get('notes') or '')]
        
        if hotels:
            for h in hotels:
                h_id = h.get('id')
                raw_h_notes = h.get('notes') or ''
                
                h_name = "Hotel Stay"
                h_map = ""
                h_contact_person = ""
                h_contact_num = ""
                h_notes = ""
                
                for part in raw_h_notes.split("||"):
                    ps = part.strip()
                    if ps.startswith("HotelName:"):
                        h_name = ps.replace("HotelName:", "").strip()
                    elif ps.startswith("MapURL:"):
                        h_map = ps.replace("MapURL:", "").strip()
                    elif ps.startswith("ContactPerson:"):
                        h_contact_person = ps.replace("ContactPerson:", "").strip()
                    elif ps.startswith("ContactNumber:"):
                        h_contact_num = ps.replace("ContactNumber:", "").strip()
                    elif ps.startswith("Contact:"): # Backward compatibility
                        h_contact_person = ps.replace("Contact:", "").strip()
                    elif ps.startswith("Notes:"):
                        h_notes = ps.replace("Notes:", "").strip()

                display_contact = f"{h_contact_person} ({h_contact_num})" if h_contact_num else h_contact_person

                with st.expander(f"🏨 {h_name}", expanded=False):
                    if h_map:
                        st.markdown(f"🗺️ **[Open Location in Google Maps]({h_map})**")
                    if display_contact:
                        st.markdown(f"📞 **Contact Desk:** {display_contact}")
                    if h_notes:
                        st.markdown(f"📝 **Details:** {h_notes}")
                        
                    st.markdown("---")
                    st.markdown("###### ✏️ Edit Hotel / Venue Information")
                    with st.form(key=f"edit_hotel_form_{h_id}"):
                        eh_name = st.text_input("Hotel / Venue Name", value=h_name, key=f"eh_name_{h_id}")
                        eh_map = st.text_input("Google Maps Link", value=h_map, key=f"eh_map_{h_id}")
                        eh_cp = st.text_input("Contact Person", value=h_contact_person, key=f"eh_cp_{h_id}")
                        eh_cnum = st.text_input("Contact Number", value=h_contact_num, key=f"eh_cnum_{h_id}")
                        eh_notes = st.text_input("Notes / Room Info", value=h_notes, key=f"eh_notes_{h_id}")
                        
                        col_hs, col_hd = st.columns(2)
                        if col_hs.form_submit_button("💾 Update Hotel"):
                            if is_configured() and eh_name:
                                clean_eh_cnum = eh_cnum.strip()
                                if clean_eh_cnum:
                                    digits_only = "".join([c for c in clean_eh_cnum if c.isdigit()])
                                    if not digits_only or len(digits_only) != len(clean_eh_cnum) or not (7 <= len(digits_only) <= 15):
                                        st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                                        st.stop()

                                new_h_notes = f"RecordType: Hotel || HotelName: {eh_name} || MapURL: {eh_map} || ContactPerson: {eh_cp} || ContactNumber: {eh_cnum} || Notes: {eh_notes}".strip(" ||")
                                update_row("photography", h_id, {"notes": new_h_notes})
                                st.success("Hotel details updated successfully!")
                                st.rerun()
                        if col_hd.form_submit_button("🗑️ Delete Hotel"):
                            if is_configured():
                                delete_row("photography", h_id)
                                st.success("Hotel details removed!")
                                st.rerun()
        else:
            st.info("No hotel stays or venue locations logged yet. Use the form above to pin locations and share maps with family.")

    with tab_trans:
        st.markdown("### 🚗 Travel, Pickup & Parking Information")
        st.markdown("Share cab coordination schedules, airport pickup instructions, and designated parking directions for guests arriving from outstation.")
        
        with st.form("travel_info_form"):
            t_cols = st.columns(2)
            travel_title = t_cols[0].text_input("Title / Route", placeholder="e.g., Airport Pickup Coordinator - Terminal 2")
            travel_map = t_cols[1].text_input("Important Pin / Maps Link (Optional)", placeholder="https://maps.app.goo.gl/...")
            
            t_det = st.columns(2)
            driver_name = t_det[0].text_input("Coordinator / Driver Name", placeholder="e.g., Ramesh Kumar")
            driver_phone = t_det[1].text_input("Coordinator / Driver Phone", placeholder="e.g., 9876543210")
            
            travel_notes = st.text_input("Schedule / Instructions", placeholder="e.g., Guest flight arrives at 6:30 PM. Placard name: Sharma Family")
            
            if st.form_submit_button("➕ Save Travel Info"):
                if is_configured() and travel_title:
                    clean_phone = driver_phone.strip()
                    if clean_phone:
                        digits_only = "".join([c for c in clean_phone if c.isdigit()])
                        if not digits_only or len(digits_only) != len(clean_phone) or not (7 <= len(digits_only) <= 15):
                            st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                            st.stop()

                    current_side_val = st.session_state.get("selected_side", "bride")
                    
                    combined_travel_notes = f"RecordType: Travel || TravelTitle: {travel_title} || DriverName: {driver_name} || DriverPhone: {driver_phone} || MapURL: {travel_map} || Notes: {travel_notes}".strip(" ||")
                    
                    insert_row("photography", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": current_side_val if current_side_val != "both" else "common",
                        "notes": combined_travel_notes
                    })
                    st.success("Travel information saved successfully!")
                    st.rerun()
                    
        st.markdown("---")
        st.markdown("### 📋 Saved Travel & Pickup Instructions")
        
        all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
        travel_items = [r for r in all_records if "RecordType: Travel" in (r.get('notes') or '')]
        
        if travel_items:
            for ti in travel_items:
                ti_id = ti.get('id')
                raw_ti_notes = ti.get('notes') or ''
                
                t_title = "Travel Info"
                t_driver_name = ""
                t_driver_phone = ""
                t_map = ""
                t_notes = ""
                
                for part in raw_ti_notes.split("||"):
                    ps = part.strip()
                    if ps.startswith("TravelTitle:"):
                        t_title = ps.replace("TravelTitle:", "").strip()
                    elif ps.startswith("DriverName:"):
                        t_driver_name = ps.replace("DriverName:", "").strip()
                    elif ps.startswith("DriverPhone:"):
                        t_driver_phone = ps.replace("DriverPhone:", "").strip()
                    elif ps.startswith("Contact:"): # Backward compatibility
                        t_driver_phone = ps.replace("Contact:", "").strip()
                    elif ps.startswith("MapURL:"):
                        t_map = ps.replace("MapURL:", "").strip()
                    elif ps.startswith("Notes:"):
                        t_notes = ps.replace("Notes:", "").strip()

                display_driver = f"{t_driver_name} ({t_driver_phone})" if t_driver_phone else t_driver_name

                with st.expander(f"🚗 {t_title}", expanded=False):
                    if display_driver:
                        st.markdown(f"📞 **Contact / Vendor:** {display_driver}")
                    if t_map:
                        st.markdown(f"🗺️ **[Open Location / Pin Link]({t_map})**")
                    if t_notes:
                        st.markdown(f"📝 **Instructions:** {t_notes}")
                        
                    st.markdown("---")
                    st.markdown("###### ✏️ Edit Travel Info")
                    with st.form(key=f"edit_travel_form_{ti_id}"):
                        et_title = st.text_input("Title / Route", value=t_title, key=f"et_title_{ti_id}")
                        et_dname = st.text_input("Coordinator / Driver Name", value=t_driver_name, key=f"et_dname_{ti_id}")
                        et_dphone = st.text_input("Coordinator / Driver Phone", value=t_driver_phone, key=f"et_dphone_{ti_id}")
                        et_map = st.text_input("Map Link", value=t_map, key=f"et_map_{ti_id}")
                        et_notes = st.text_input("Instructions", value=t_notes, key=f"et_notes_{ti_id}")
                        
                        col_ts, col_td = st.columns(2)
                        if col_ts.form_submit_button("💾 Update Travel"):
                            if is_configured() and et_title:
                                clean_et_phone = et_dphone.strip()
                                if clean_et_phone:
                                    digits_only = "".join([c for c in clean_et_phone if c.isdigit()])
                                    if not digits_only or len(digits_only) != len(clean_et_phone) or not (7 <= len(digits_only) <= 15):
                                        st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                                        st.stop()

                                new_t_notes = f"RecordType: Travel || TravelTitle: {et_title} || DriverName: {et_dname} || DriverPhone: {et_dphone} || MapURL: {et_map} || Notes: {et_notes}".strip(" ||")
                                update_row("photography", ti_id, {"notes": new_t_notes})
                                st.success("Travel details updated successfully!")
                                st.rerun()
                        if col_td.form_submit_button("🗑️ Delete Travel"):
                            if is_configured():
                                delete_row("photography", ti_id)
                                st.success("Travel detail removed!")
                                st.rerun()
        else:
            st.info("No travel or pickup details added yet. Use the form above to coordinate transit.")

    with tab_contacts:
        st.markdown("### 📞 Emergency & Family Helpline Directory")
        st.markdown("Keep key emergency phone numbers handy (e.g., event coordinators, medical assistance, caterer lead, and key family members managing operations).")
        
        with st.form("emergency_contact_form"):
            c_cols = st.columns(2)
            contact_name = c_cols[0].text_input("Contact Name", placeholder="e.g., Event Manager - Mr. Patil")
            phone_number = c_cols[1].text_input("Phone Number", placeholder="e.g., 9876543210")
            
            alt_info = st.text_input("Alternative Info / Availability / Role", placeholder="e.g., Available 24/7 at Banquet Entrance")
            
            if st.form_submit_button("➕ Save Helpline Contact"):
                if is_configured() and contact_name and phone_number:
                    clean_phone = phone_number.strip()
                    digits_only = "".join([c for c in clean_phone if c.isdigit()])
                    if not digits_only or len(digits_only) != len(clean_phone) or not (7 <= len(digits_only) <= 15):
                        st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                        st.stop()

                    current_side_val = st.session_state.get("selected_side", "bride")
                    
                    combined_contact_notes = f"RecordType: Contact || ContactName: {contact_name} || Phone: {phone_number} || Notes: {alt_info}".strip(" ||")
                    
                    insert_row("photography", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": current_side_val if current_side_val != "both" else "common",
                        "notes": combined_contact_notes
                    })
                    st.success("Emergency helpline contact saved successfully!")
                    st.rerun()
                    
        st.markdown("---")
        st.markdown("### 📋 Saved Helpline Contacts")
        
        all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
        contacts = [r for r in all_records if "RecordType: Contact" in (r.get('notes') or '')]
        
        if contacts:
            for co in contacts:
                co_id = co.get('id')
                raw_co_notes = co.get('notes') or ''
                
                c_name = "Contact"
                c_phone = ""
                c_notes = ""
                
                for part in raw_co_notes.split("||"):
                    ps = part.strip()
                    if ps.startswith("ContactName:"):
                        c_name = ps.replace("ContactName:", "").strip()
                    elif ps.startswith("Phone:"):
                        c_phone = ps.replace("Phone:", "").strip()
                    elif ps.startswith("Notes:"):
                        c_notes = ps.replace("Notes:", "").strip()

                with st.expander(f"📞 {c_name} — 📱 {c_phone}", expanded=False):
                    if c_notes:
                        st.markdown(f"📝 **Details / Availability:** {c_notes}")
                        
                    st.markdown("---")
                    st.markdown("###### ✏️ Edit Contact Details")
                    with st.form(key=f"edit_contact_form_{co_id}"):
                        ec_name = st.text_input("Contact Name", value=c_name, key=f"ec_name_{co_id}")
                        ec_phone = st.text_input("Phone Number", value=c_phone, key=f"ec_phone_{co_id}")
                        ec_notes = st.text_input("Availability / Notes", value=c_notes, key=f"ec_notes_{co_id}")
                        
                        col_cs, col_cd = st.columns(2)
                        if col_cs.form_submit_button("💾 Update Contact"):
                            if is_configured() and ec_name:
                                clean_ec_phone = ec_phone.strip()
                                ec_digits = "".join([c for c in clean_ec_phone if c.isdigit()])
                                if not ec_digits or len(ec_digits) != len(clean_ec_phone) or not (7 <= len(ec_digits) <= 15):
                                    st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
                                    st.stop()

                                new_c_notes = f"RecordType: Contact || ContactName: {ec_name} || Phone: {ec_phone} || Notes: {ec_notes}".strip(" ||")
                                update_row("photography", co_id, {"notes": new_c_notes})
                                st.success("Contact details updated successfully!")
                                st.rerun()
                        if col_cd.form_submit_button("🗑️ Delete Contact"):
                            if is_configured():
                                delete_row("photography", co_id)
                                st.success("Contact removed!")
                                st.rerun()
        else:
            st.info("No helpline contacts added yet. Use the form above to log emergency numbers.")

    with tab_mem:
        st.markdown("### 🌐 Shared Media & Album Links")
        st.markdown("Drop your Google Drive, Google Photos, or shared cloud folder links here after ceremonies so family and guests can easily upload or access photos and videos.")
        
        with st.form("album_form"):
            ac_cols = st.columns(2)
            album_title = ac_cols[0].text_input("Album / Ceremony Name", placeholder="e.g., Haldi Ceremony - Mobile Uploads")
            album_type = ac_cols[1].selectbox("Platform", ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"])
            
            link_cols = st.columns(2)
            album_url = link_cols[0].text_input("Shared Link URL", placeholder="https://photos.app.goo.gl/...")
            shared_by = link_cols[1].text_input("Shared By / Family Member", placeholder="e.g., Rahul Mama")
            
            album_notes = st.text_input("Description / Instructions", placeholder="e.g., Please upload your phone pictures here after the event!")
            
            if st.form_submit_button("➕ Add Shared Album Link"):
                if is_configured() and album_title and album_url:
                    current_side_val = st.session_state.get("selected_side", "bride")
                    
                    combined_album_notes = f"RecordType: Album || AlbumTitle: {album_title} || Type: {album_type} || URL: {album_url} || Author: {shared_by} || Notes: {album_notes}".strip(" ||")
                    
                    insert_row("photography", {
                        "wedding_id": st.session_state.wedding_id,
                        "side": current_side_val if current_side_val != "both" else "common",
                        "notes": combined_album_notes
                    })
                    st.success("Shared album link added successfully!")
                    st.rerun()
                    
        st.markdown("---")
        st.markdown("### 📂 Active Family Album Links")
        
        all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
        albums = [r for r in all_records if "RecordType: Album" in (r.get('notes') or '') or ("AlbumTitle:" in (r.get('notes') or '') and "HotelName:" not in (r.get('notes') or '') and "TravelInfo:" not in (r.get('notes') or '') and "ContactName:" not in (r.get('notes') or ''))]
        
        if albums:
            for alb in albums:
                alb_id = alb.get('id')
                raw_alb_notes = alb.get('notes') or ''
                
                a_title = "Shared Album"
                a_type = "Google Photos"
                a_url = ""
                a_author = "Family"
                a_notes = ""
                
                for part in raw_alb_notes.split("||"):
                    ps = part.strip()
                    if ps.startswith("AlbumTitle:"):
                        a_title = ps.replace("AlbumTitle:", "").strip()
                    elif ps.startswith("Type:"):
                        a_type = ps.replace("Type:", "").strip()
                    elif ps.startswith("URL:"):
                        a_url = ps.replace("URL:", "").strip()
                    elif ps.startswith("Author:"):
                        a_author = ps.replace("Author:", "").strip()
                    elif ps.startswith("Notes:"):
                        a_notes = ps.replace("Notes:", "").strip()

                with st.expander(f"📁 {a_title} ({a_type}) — Shared by: {a_author or 'Family'}", expanded=False):
                    if a_url:
                        st.markdown(f"🔗 **[Click here to open album / upload photos]({a_url})**")
                    if a_notes:
                        st.markdown(f"📝 **Notes:** {a_notes}")
                        
                    st.markdown("---")
                    st.markdown("###### ✏️ Edit Album Link")
                    with st.form(key=f"edit_album_form_{alb_id}"):
                        e_title = st.text_input("Album Name", value=a_title, key=f"e_title_{alb_id}")
                        e_type = st.selectbox("Platform", ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"], index=["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"].index(a_type) if a_type in ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"] else 0, key=f"e_type_{alb_id}")
                        e_url = st.text_input("Link URL", value=a_url, key=f"e_url_{alb_id}")
                        e_author = st.text_input("Shared By", value=a_author, key=f"e_author_{alb_id}")
                        e_notes = st.text_input("Notes", value=a_notes, key=f"e_notes_{alb_id}")
                        
                        col_s, col_d = st.columns(2)
                        if col_s.form_submit_button("💾 Update Album"):
                            if is_configured() and e_title:
                                new_alb_notes = f"RecordType: Album || AlbumTitle: {e_title} || Type: {e_type} || URL: {e_url} || Author: {e_author} || Notes: {e_notes}".strip(" ||")
                                update_row("photography", alb_id, {"notes": new_alb_notes})
                                st.success("Album link updated successfully!")
                                st.rerun()
                        if col_d.form_submit_button("🗑️ Delete Album"):
                            if is_configured():
                                delete_row("photography", alb_id)
                                st.success("Album link removed!")
                                st.rerun()
        else:
            st.info("No shared albums added yet. Use the form above to add Google Drive or Google Photos links.")

# ---------- Backup & Settings ----------
elif page == "⚙️ Backup & Settings":
    page_header("⚙️ Backup & Settings", "Download backups, check the database and review security")
    st.caption(f"Logged in as **{selected_profile}** • Wedding: **{name}** on {wd.strftime('%d %B %Y')} ({days_left} days to go)")

    st.subheader("📥 Download a backup")
    st.write("Take an Excel copy of everything you can see (one sheet per section). Handy to keep offline, share with a "
             "planner, or just have if the internet fails on the day.")
    backup_tables = {
        "Functions": "wedding_functions", "Checklist": "tasks", "Guests": "guests", "Rooms": "rooms",
        "Budget": "budgets", "Payments": "payments", "Vendors": "vendors", "Jewellery": "jewellery",
        "Grooming": "grooming", "Attire": "attire", "Event Brief": "event_cues", "Lifafa": "lifafa", "Rituals": "rituals", "Guruji": "guruji", "Logistics": "logistics",
        "Photography & Info": "photography",
    }
    if not is_configured():
        st.info("Connect Supabase to enable backups.")
    else:
        if st.button("📦 Prepare backup", key="prepare_backup"):
            with st.spinner("Collecting your data..."):
                sheets = {}
                for sheet_name, table in backup_tables.items():
                    rows = filter_by_side(safe_rows(table, 5000))
                    if rows:
                        sheets[sheet_name] = pd.DataFrame(rows)
                st.session_state.backup_bytes = tables_to_excel_bytes(sheets)
                st.session_state.backup_stamp = date.today().isoformat()
        if st.session_state.get("backup_bytes"):
            st.download_button(
                "⬇️ Download Excel backup",
                data=st.session_state.backup_bytes,
                file_name=f"wedding_backup_{selected_profile.lower()}_{st.session_state.backup_stamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            st.caption(f"Backup prepared on {st.session_state.backup_stamp}. Click **Prepare backup** again for a fresh copy.")

    st.markdown("---")
    st.subheader("🩺 Database health check")
    required_columns = {
        "wedding_functions": ["side", "sort_order", "guests_est", "budget_inr", "event_time"],
        "guests": ["side", "event_type", "pax", "rsvp", "invite_status", "guest_type", "called", "whatsapp_sent"],
        "rooms": ["side", "hotel", "adults", "children", "room_type", "notes"],
        "budgets": ["side", "notes"],
        "payments": ["side", "category", "total_contract", "notes"],
        "photography": ["side", "notes"],
    }
    if st.button("🔄 Re-check database", key="recheck_db"):
        _columns_available.clear()
    if not is_configured():
        st.info("Supabase is not configured, so there is nothing to check.")
    else:
        missing_by_table = {
            table: [c for c in cols if not has_columns(table, c)]
            for table, cols in required_columns.items()
        }
        missing_by_table = {t: m for t, m in missing_by_table.items() if m}
        if not missing_by_table:
            st.success("✅ Database is up to date — all newer features are available.")
        else:
            st.warning("Some newer features are switched off because these columns are missing:")
            for table, missing in missing_by_table.items():
                st.write(f"- `{table}`: {', '.join(missing)}")
            st.info("Open the Supabase **SQL Editor**, paste the contents of `database/schema.sql` and run it. "
                    "It is safe to run more than once. Then click **Re-check database**.")
        try:
            list_media(1)
            st.success("✅ WhatsApp file sharing is ready (upload a PDF / video in People → Broadcast).")
        except Exception:
            st.info("📎 Uploading PDFs / videos for WhatsApp broadcasts isn't set up yet. Run the latest `database/schema.sql` "
                    "(it creates the file bucket). Pasting a Drive / YouTube link works without it.")

    st.markdown("---")
    st.subheader("🔐 Security")
    if _using_default_passkeys():
        st.warning("Default passkeys are still active — anyone who guesses `bride123` / `groom123` can see your private data. "
                   "Set your own under `[access]` in `.streamlit/secrets.toml` (or Streamlit Cloud → Settings → Secrets).")
        st.code('[access]\nbride = "choose-a-strong-passkey"\ngroom = "choose-another-passkey"', language="toml")
    else:
        st.success("Custom passkeys are in use.")
