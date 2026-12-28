"""Pure, UI-free helpers for the wedding planner (easy to unit test)."""
import re
from datetime import date, timedelta
from io import BytesIO

import pandas as pd

# ---------------------------------------------------------------- dates

def parse_date(value):
    """Best-effort conversion of a DB/Excel value to a date, else None."""
    if value is None or value is pd.NaT:
        return None
    if isinstance(value, date):
        return value if not hasattr(value, "date") else value.date()
    text = str(value).strip()[:10]
    if not text or text.lower() in ("nan", "nat", "none"):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def to_int(value, default=0):
    """int() that tolerates None / NaN / junk."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    return default if num != num else int(num)


# ---------------------------------------------------------------- WhatsApp

def whatsapp_number(phone, default_country_code="91"):
    """Digits-only international number for wa.me links, or '' if unusable.

    wa.me needs the country code; guests are usually saved as plain 10-digit
    Indian mobiles, so those get the default country code prefixed.
    """
    digits = re.sub(r"\D", "", _clean_text(phone))
    if digits.startswith("00"):
        digits = digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10:
        digits = default_country_code + digits
    return digits if 10 <= len(digits) <= 15 else ""


def render_template(template, **values):
    """Fill {name}-style placeholders without crashing on stray braces."""
    class _Keep(dict):
        def __missing__(self, key):
            return "{" + key + "}"

    try:
        return str(template).format_map(_Keep(values))
    except (ValueError, IndexError, KeyError, AttributeError):
        out = str(template)
        for key, val in values.items():
            out = out.replace("{" + key + "}", str(val))
        return out


# ---------------------------------------------------------------- tasks

DONE_STATUSES = {"done", "completed", "complete"}


def is_done(task):
    return str(task.get("status") or "").strip().lower() in DONE_STATUSES


def task_bucket(task, today=None):
    """One of: done | overdue | this_week | upcoming | no_date."""
    today = today or date.today()
    if is_done(task):
        return "done"
    due = parse_date(task.get("due_date"))
    if due is None:
        return "no_date"
    if due < today:
        return "overdue"
    if due <= today + timedelta(days=7):
        return "this_week"
    return "upcoming"


def sort_tasks_by_due(tasks):
    """Open tasks first, soonest due first; undated tasks last."""
    return sorted(
        tasks,
        key=lambda t: (is_done(t), parse_date(t.get("due_date")) or date.max),
    )


# (days before wedding, category, title, priority, who it applies to)
_STARTER_TASKS = [
    (120, "Venue & Catering", "Confirm venue / mangal karyalay booking and dates", "Urgent", "all"),
    (120, "Rituals & Pandit Ji", "Fix muhurat and confirm Guruji for all ceremonies", "Urgent", "all"),
    (100, "Photography & Videography", "Book photographer / videographer and share shot list", "High", "all"),
    (90, "Venue & Catering", "Menu tasting and finalise caterer (Kelvan + wedding lunch)", "High", "all"),
    (90, "Decor & Florals", "Finalise decorator, mandap design and flower plan", "High", "all"),
    (75, "Invitations & Stationery", "Finalise guest list (both sides) with phone numbers", "High", "all"),
    (75, "Invitations & Stationery", "Print Shaadi Patrika / reception invitations", "High", "all"),
    (60, "Attire & Jewelry", "Bride: Nauvari / Paithani saree, blouse and mundavlya ready", "High", "bride"),
    (60, "Attire & Jewelry", "Groom: dhoti-kurta / sherwani, safa and accessories ready", "High", "groom"),
    (60, "Makeup & Grooming", "Book makeup artist / salon and schedule trials", "Medium", "all"),
    (60, "Logistics & Transport", "Book stay for outstation guests and start room allocation", "High", "all"),
    (45, "Invitations & Stationery", "Start distributing invitations (cards + WhatsApp)", "High", "all"),
    (45, "Attire & Jewelry", "Buy / collect mangalsutra, thushi and other jewellery", "Medium", "all"),
    (30, "Logistics & Transport", "Confirm transport, parking and airport / station pickups", "Medium", "all"),
    (30, "Rituals & Pandit Ji", "Get samagri list from Guruji and buy puja items", "High", "all"),
    (21, "Invitations & Stationery", "RSVP follow-up calls to pending guests", "High", "all"),
    (14, "Venue & Catering", "Share final headcount with caterer and venue", "Urgent", "all"),
    (14, "Attire & Jewelry", "Final fittings / alterations of all outfits", "High", "all"),
    (10, "Gifts & Favors", "Pack return gifts and thamboolam bags", "Medium", "all"),
    (7, "General / Other", "Prepare balance-payment envelopes for vendors", "High", "all"),
    (7, "General / Other", "Assemble emergency kit (first aid, safety pins, chargers)", "Medium", "all"),
    (7, "General / Other", "Share final run-of-show with family point persons", "High", "all"),
    (3, "Logistics & Transport", "Confirm vendor arrival times and send location pins", "High", "all"),
    (1, "Venue & Catering", "Final venue walk-through with decorator and caterer", "High", "all"),
]


def starter_tasks(wedding_date, side="common", today=None):
    """Suggested countdown tasks for this side, as dicts ready to insert.

    Due dates are wedding_date minus the lead time, but never earlier than
    today so nothing is created already overdue.
    """
    today = today or date.today()
    out = []
    for days, category, title, priority, who in _STARTER_TASKS:
        if who != "all" and side in ("bride", "groom") and who != side:
            continue
        due = max(wedding_date - timedelta(days=days), today)
        out.append({
            "title": title,
            "due_date": due.isoformat(),
            "priority": priority,
            "category": category,
        })
    return out


# ---------------------------------------------------------------- rooms

def first_value(row, *keys, default=""):
    """First non-empty value among several possible column names."""
    for key in keys:
        val = row.get(key)
        if val is not None and str(val).strip() and str(val).lower() != "nan":
            return val
    return default


def find_room_conflicts(rooms):
    """Pairs of allocations sharing a hotel + room number on overlapping dates.

    A check-out day equal to the next check-in day is not a conflict.
    """
    keyed = []
    for r in rooms:
        hotel = str(first_value(r, "hotel", "building_hotel")).strip().lower()
        number = str(first_value(r, "room_no", "room_no.")).strip().lower()
        end = parse_date(first_value(r, "check_out", "check-out", default=None))
        start = parse_date(first_value(r, "check_in", "check-in", default=None))
        if number and start and end:
            keyed.append((hotel, number, start, end, r))

    conflicts = []
    for i, (h1, n1, s1, e1, r1) in enumerate(keyed):
        for h2, n2, s2, e2, r2 in keyed[i + 1:]:
            if (h1, n1) == (h2, n2) and s1 < e2 and s2 < e1:
                conflicts.append((r1, r2))
    return conflicts


# ---------------------------------------------------------------- sharing / export

def schedule_share_text(name, wedding_date, functions, today=None):
    """WhatsApp-friendly text of the function schedule."""
    today = today or date.today()
    days_left = max((wedding_date - today).days, 0)

    def _key(f):
        return (parse_date(first_value(f, "event_date", "planned_date", default=None)) or date.max,
                to_int(f.get("sort_order")))

    lines = [f"💍 {name}", f"📅 {wedding_date.strftime('%d %b %Y')} • {days_left} days to go", ""]
    for i, f in enumerate(sorted(functions, key=_key), 1):
        fname = first_value(f, "name", "function_event", default="Function")
        when = parse_date(first_value(f, "event_date", "planned_date", default=None))
        time_txt = str(first_value(f, "event_time", "time", default="")).strip()
        venue = str(first_value(f, "venue", "location", default="")).strip()
        date_txt = when.strftime("%a, %d %b %Y") if when else "Date TBD"
        lines.append(f"{i}. {fname} — {date_txt}" + (f", {time_txt}" if time_txt else ""))
        if venue:
            lines.append(f"   📍 {venue}")
    return "\n".join(lines)


def tables_to_excel_bytes(sheets):
    """{sheet_name: DataFrame} -> .xlsx bytes (internal columns dropped)."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        if not sheets:
            pd.DataFrame().to_excel(writer, sheet_name="Empty", index=False)
        for sheet, df in sheets.items():
            df = df.drop(columns=[c for c in ("wedding_id",) if c in df.columns]).copy()
            for col in df.columns:
                if isinstance(df[col].dtype, pd.DatetimeTZDtype):
                    df[col] = df[col].dt.tz_localize(None)
            df.to_excel(writer, sheet_name=sheet[:31], index=False)
    return buffer.getvalue()


# ---------------------------------------------------------------- money

def _num(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    return 0.0 if number != number else number


def vendor_balances(vendors, payments):
    """Contract, paid and balance per vendor, biggest balance first.

    The app stores the vendor's total contract on every payment row, so the
    contract is the largest total_contract logged for that payee.
    """
    paid, contract, pay_name, pay_cat = {}, {}, {}, {}
    for p in payments:
        payee = str(p.get("payee") or "").strip()
        if not payee:
            continue
        key = payee.lower()
        pay_name.setdefault(key, payee)
        pay_cat.setdefault(key, str(p.get("category") or "").strip())
        paid[key] = paid.get(key, 0.0) + _num(p.get("amount"))
        contract[key] = max(contract.get(key, 0.0), _num(p.get("total_contract")))

    entries = {}
    for v in vendors:
        vname = str(v.get("name") or "").strip()
        if vname:
            entries.setdefault(vname.lower(), (vname, str(v.get("category") or "").strip()))
    for key, payee in pay_name.items():
        entries.setdefault(key, (payee, pay_cat.get(key, "")))

    rows = []
    for key, (vname, category) in entries.items():
        total, got = contract.get(key, 0.0), paid.get(key, 0.0)
        balance = max(total - got, 0.0)
        if total <= 0 and got <= 0:
            status = "No payments logged"
        elif total <= 0:
            status = "Contract amount missing"
        elif balance <= 0:
            status = "Settled"
        else:
            status = "Balance due"
        rows.append({"vendor": vname, "category": category, "contract": total,
                     "paid": got, "balance": balance, "status": status})
    return sorted(rows, key=lambda r: (-r["balance"], r["vendor"].lower()))


def budget_health(budgets, payments, near_pct=90):
    """Planned vs spent per budget category, most-used first.

    spent is the larger of the committed 'actual' figure and the cash already
    paid. status: over | near | ok | no_budget.
    """
    planned, committed, paid, label = {}, {}, {}, {}
    for b in budgets:
        cat = str(b.get("category") or "").strip()
        if cat:
            key = cat.lower()
            label.setdefault(key, cat)
            planned[key] = planned.get(key, 0.0) + _num(b.get("planned"))
            committed[key] = committed.get(key, 0.0) + _num(b.get("actual"))
    for p in payments:
        cat = str(p.get("category") or "").strip()
        if cat:
            key = cat.lower()
            label.setdefault(key, cat)
            paid[key] = paid.get(key, 0.0) + _num(p.get("amount"))

    rows = []
    for key, cat in label.items():
        plan = planned.get(key, 0.0)
        spent = max(committed.get(key, 0.0), paid.get(key, 0.0))
        if plan <= 0 and spent <= 0:
            continue
        used_pct = spent / plan * 100 if plan > 0 else None
        if plan <= 0:
            status = "no_budget"
        elif spent > plan:
            status = "over"
        elif used_pct >= near_pct:
            status = "near"
        else:
            status = "ok"
        rows.append({"category": cat, "planned": plan, "committed": committed.get(key, 0.0),
                     "paid": paid.get(key, 0.0), "spent": spent, "remaining": plan - spent,
                     "used_pct": used_pct, "status": status})
    return sorted(rows, key=lambda r: -(r["used_pct"] if r["used_pct"] is not None else float("inf")))


# ---------------------------------------------------------------- owners & digest

def tasks_by_owner(tasks, today=None):
    """Tasks grouped by owner (blank -> 'Unassigned'): most overdue first."""
    today = today or date.today()
    groups = {}
    for t in tasks:
        owner = str(t.get("owner") or "").strip() or "Unassigned"
        group = groups.setdefault(owner.lower(), {"owner": owner, "open": [], "overdue": 0, "done": 0})
        bucket = task_bucket(t, today)
        if bucket == "done":
            group["done"] += 1
        else:
            group["open"].append(t)
            if bucket == "overdue":
                group["overdue"] += 1
    for group in groups.values():
        group["open"] = sort_tasks_by_due(group["open"])
    return sorted(groups.values(),
                  key=lambda g: (g["owner"] == "Unassigned", -g["overdue"], -len(g["open"]), g["owner"].lower()))


def _due_phrase(task, today):
    due = parse_date(task.get("due_date"))
    if due is None:
        return "no due date"
    if due < today:
        return f"⚠️ overdue since {due.strftime('%d %b')}"
    return f"due {due.strftime('%d %b')}"


def owner_task_text(owner, open_tasks, wedding_name, today=None):
    """WhatsApp-ready to-do list for one person."""
    today = today or date.today()
    if not open_tasks:
        return f"✅ {owner}: nothing pending for {wedding_name}. Thank you!"
    lines = [f"📋 {owner}'s to-do list — {wedding_name}", ""]
    for i, t in enumerate(open_tasks, 1):
        lines.append(f"{i}. {t.get('title') or 'Task'} — {_due_phrase(t, today)}")
    return "\n".join(lines)


def daily_digest_text(name, wedding_date, tasks, functions, balances, rsvp_pending=0, today=None, limit=5):
    """One WhatsApp message with what needs attention today."""
    today = today or date.today()
    days_left = max((wedding_date - today).days, 0)
    lines = [f"🌅 {name} — {today.strftime('%a, %d %b')}", f"⏳ {days_left} days to go", ""]

    def _task_line(t):
        owner = str(t.get("owner") or "").strip()
        return f"• {t.get('title')}" + (f" ({owner})" if owner else "") + f" — {_due_phrase(t, today)}"

    def _section(title, items):
        lines.append(f"{title} ({len(items)})")
        lines.extend(_task_line(t) for t in items[:limit])
        if len(items) > limit:
            lines.append(f"  …and {len(items) - limit} more")
        lines.append("")

    open_tasks = sort_tasks_by_due([t for t in tasks if t.get("title") and not is_done(t)])
    overdue = [t for t in open_tasks if task_bucket(t, today) == "overdue"]
    soon = [t for t in open_tasks if task_bucket(t, today) == "this_week"]
    if overdue:
        _section("⚠️ Overdue", overdue)
    if soon:
        _section("📌 Due in the next 7 days", soon)

    coming = []
    for f in functions:
        when = parse_date(first_value(f, "event_date", "planned_date", default=None))
        if when and today <= when <= today + timedelta(days=7):
            coming.append((when, f))
    if coming:
        lines.append("🪔 Coming up")
        for when, f in sorted(coming, key=lambda c: c[0]):
            time_txt = str(first_value(f, "event_time", "time", default="")).strip()
            lines.append(f"• {first_value(f, 'name', 'function_event', default='Function')} — {when.strftime('%a, %d %b')}"
                         + (f", {time_txt}" if time_txt else ""))
        lines.append("")

    owed = [b for b in balances if b.get("status") == "Balance due"]
    if owed:
        total = sum(b["balance"] for b in owed)
        lines.append(f"💳 Vendor balances pending: ₹{total:,.0f} across {len(owed)} vendor(s)")
        lines.extend(f"• {b['vendor']}: ₹{b['balance']:,.0f}" for b in owed[:3])
        lines.append("")
    if rsvp_pending:
        lines.append(f"🙋 RSVPs still pending: {rsvp_pending}")
        lines.append("")

    if not (overdue or soon or coming or owed or rsvp_pending):
        lines.append("🎉 Nothing urgent today.")
    return "\n".join(lines).rstrip()


# ---------------------------------------------------------------- contacts

def vendor_contact_rows(vendors):
    """Vendor contacts by category, each with a ready wa.me link."""
    rows = []
    for v in vendors:
        vname = str(v.get("name") or "").strip()
        if not vname:
            continue
        phone = str(first_value(v, "phone", default="")).strip()
        person = str(first_value(v, "contact_person", default="")).strip()
        phone = "" if phone.upper() == "N/A" else phone
        person = "" if person.upper() == "N/A" else person
        number = whatsapp_number(phone)
        rows.append({
            "category": str(v.get("category") or "").strip(),
            "vendor": vname,
            "contact_person": person,
            "phone": phone,
            "whatsapp": f"https://wa.me/{number}" if number else "",
        })
    return sorted(rows, key=lambda r: (r["category"] == "", r["category"].lower(), r["vendor"].lower()))


def contact_sheet_text(name, rows):
    """Plain-text vendor contact sheet to print or paste into a group."""
    lines = [f"📞 {name} — Vendor contact sheet", ""]
    current = object()
    for r in rows:
        if r["category"] != current:
            current = r["category"]
            lines.append(f"■ {current or 'Other'}")
        who = f" ({r['contact_person']})" if r["contact_person"] else ""
        lines.append(f"  • {r['vendor']}{who}: {r['phone'] or 'no number saved'}")
    return "\n".join(lines)


# ---------------------------------------------------------------- guests

GUEST_TYPES = ["Not set", "Immediate Family", "Relative", "Family Friend", "Friend",
               "Colleague", "Neighbour", "VIP / Elder", "Other"]

_TRUE_WORDS = {"true", "t", "yes", "y", "1", "done", "called", "sent"}


def to_bool(value):
    """True/False from DB booleans, 'Yes'/'1' text or numbers; None/NaN/junk -> False."""
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip().lower() in _TRUE_WORDS
    try:
        if value != value:  # NaN
            return False
        return bool(value)
    except (TypeError, ValueError):
        return False


# Checked in order, so "family friend" / "brother's friend" don't fall into a broader group.
_TYPE_WORDS = [
    ("Colleague", {"colleague", "colleagues", "coworker", "office", "work", "boss", "manager"}),
    ("Neighbour", {"neighbour", "neighbours", "neighbor", "neighbors"}),
    ("Friend", {"friend", "friends", "buddy", "classmate", "roommate"}),
    ("VIP / Elder", {"vip", "elder", "chief", "guest of honour"}),
    ("Relative", {"cousin", "cousins"}),
    ("Immediate Family", {"mother", "father", "mom", "dad", "parent", "parents", "brother", "sister",
                          "sibling", "siblings", "grandfather", "grandmother", "grandparent",
                          "grandparents", "son", "daughter", "bhai", "didi", "tai", "dada", "aai", "baba"}),
    ("Relative", {"uncle", "aunt", "aunty", "relative", "relatives", "family", "mama", "mami",
                  "kaka", "kaku", "nephew", "niece", "maushi", "atya"}),
]


def _clean_text(value, default=""):
    """str(value) with None / NaN / pd.NA treated as missing."""
    if value is None or value is pd.NA:
        return default
    try:
        if value != value:  # NaN
            return default
    except (TypeError, ValueError):
        return default
    text = str(value).strip()
    return text if text else default


def guess_guest_type(text, options=None):
    """Map free text (e.g. an Excel 'Relation' cell) onto one of the guest types."""
    options = list(options or GUEST_TYPES)
    raw = _clean_text(text)
    if not raw or raw.lower() in ("nan", "none"):
        return "Not set"
    lookup = {o.lower(): o for o in options}
    if raw.lower() in lookup:
        return lookup[raw.lower()]
    words = set(re.findall(r"[a-z]+", raw.lower()))
    if {"family", "friend"} <= words or {"family", "friends"} <= words:
        guess = "Family Friend"
    else:
        guess = next((label for label, keys in _TYPE_WORDS if words & keys), "Other")
    return guess if guess in lookup.values() else "Other"


def guest_reached(guest):
    """True once we have contacted this guest: called, WhatsApp'd or invite sent."""
    invite = _clean_text(guest.get("invite_status")).lower()
    return (to_bool(guest.get("called")) or to_bool(guest.get("whatsapp_sent"))
            or invite in ("sent", "card delivered"))


def _pct(part, whole):
    return int(round(100 * part / whole)) if whole else 0


def _rsvp_key(guest):
    key = _clean_text(guest.get("rsvp"), "pending").lower()
    return key if key in ("yes", "maybe", "no") else "pending"


def guest_outreach_stats(guests):
    """Headline numbers for the guest directory (entries = rows, people = sum of pax)."""
    guests = list(guests)
    entries = len(guests)
    people = sum(to_int(g.get("pax"), 1) for g in guests)
    called = sum(1 for g in guests if to_bool(g.get("called")))
    whatsapp = sum(1 for g in guests if to_bool(g.get("whatsapp_sent")))
    not_reached = [g for g in guests if not guest_reached(g)]
    # Contacted but still no RSVP: the people to nudge next
    chase = [g for g in guests if guest_reached(g) and _rsvp_key(g) == "pending"]
    replied = sum(1 for g in guests if _rsvp_key(g) != "pending")
    return {
        "entries": entries,
        "people": people,
        "called": called,
        "called_pct": _pct(called, entries),
        "whatsapp": whatsapp,
        "whatsapp_pct": _pct(whatsapp, entries),
        "not_reached": len(not_reached),
        "not_reached_people": sum(to_int(g.get("pax"), 1) for g in not_reached),
        "chase": len(chase),
        "chase_people": sum(to_int(g.get("pax"), 1) for g in chase),
        "replied": replied,
        "response_pct": _pct(replied, entries),
        "avg_party": round(people / entries, 1) if entries else 0.0,
        "no_phone": sum(1 for g in guests if not whatsapp_number(g.get("phone"))),
    }


def guest_type_breakdown(guests, order=None):
    """One row per guest type present: entries, people, share of people and RSVP split (people)."""
    order = list(order or GUEST_TYPES)
    lookup = {o.lower(): o for o in order}
    buckets = {}
    for g in guests:
        raw = _clean_text(g.get("guest_type"))
        label = lookup.get(raw.lower(), "Other" if raw else "Not set")
        row = buckets.setdefault(label, {"type": label, "entries": 0, "people": 0,
                                         "yes": 0, "maybe": 0, "pending": 0, "no": 0})
        pax = to_int(g.get("pax"), 1)
        row["entries"] += 1
        row["people"] += pax
        row[_rsvp_key(g)] += pax
    total_people = sum(r["people"] for r in buckets.values())
    rows = sorted(buckets.values(), key=lambda r: (-r["people"], order.index(r["type"]) if r["type"] in order else 99))
    for r in rows:
        r["share_pct"] = _pct(r["people"], total_people)
    return rows


# ---------------------------------------------------------------- broadcast

MEDIA_TYPES = {
    "pdf": "application/pdf",
    "mp4": "video/mp4",
    "mov": "video/quicktime",
    "webm": "video/webm",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
}


def is_http_url(text):
    """True for a usable http(s) link such as a Drive / YouTube / Supabase URL."""
    text = _clean_text(text)
    return bool(re.match(r"^https?://[^\s/]+\.[^\s/]+", text, re.IGNORECASE)) and " " not in text


def safe_filename(name, max_len=80):
    """URL-safe storage name that keeps the extension (spaces become dashes)."""
    base = _clean_text(name).replace("\\", "/").split("/")[-1]
    stem, dot, ext = base.rpartition(".")
    if not dot:
        stem, ext = base, ""
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-._") or "file"
    ext = re.sub(r"[^A-Za-z0-9]", "", ext).lower()
    stem = stem[: max(1, max_len - len(ext) - 1)]
    return f"{stem}.{ext}" if ext else stem


def human_size(num_bytes):
    """12345678 -> '11.8 MB'."""
    size = float(to_int(num_bytes, 0))
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def with_attachment(message, url, label=""):
    """Append a tap-to-open file link to a WhatsApp message (links can't carry files)."""
    message = _clean_text(message)
    url = _clean_text(url)
    if not is_http_url(url):
        return message
    label = _clean_text(label)
    line = f"📎 {label}: {url}" if label else f"📎 {url}"
    return f"{message}\n\n{line}" if message else line


def guests_to_vcf(guests, org="Wedding Guests"):
    """vCard file text for guests with a usable number, to import into a phone
    so a native WhatsApp Broadcast list can be built from them."""
    def esc(value):
        return (str(value).replace("\\", "\\\\").replace(",", "\\,")
                .replace(";", "\\;").replace("\n", " ").strip())

    cards = []
    for g in guests:
        number = whatsapp_number(g.get("phone"))
        name = _clean_text(g.get("name"))
        if not number or not name:
            continue
        cards.append("\r\n".join([
            "BEGIN:VCARD", "VERSION:3.0", f"FN:{esc(name)}", f"N:{esc(name)};;;;",
            f"ORG:{esc(org)}", f"TEL;TYPE=CELL:+{number}", "END:VCARD",
        ]))
    return "\r\n".join(cards) + ("\r\n" if cards else "")
