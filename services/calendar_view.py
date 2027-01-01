"""Wedding-week sequence view: a compact, time-ordered day-by-day plan with filters."""
import html
from datetime import date, timedelta

import streamlit as st

from services.extras import CUE_KINDS, _canon, _time_key
from services.helpers import first_value, is_done, parse_date, to_int

KIND_FUNCTION, KIND_PLAN, KIND_TASK, KIND_PAYMENT = "Functions", "Event plan", "Tasks", "Payments"
KINDS = [KIND_FUNCTION, KIND_PLAN, KIND_TASK, KIND_PAYMENT]
TASK_STATUSES = ["Open", "Overdue", "Done"]
WINDOWS = ["Wedding fortnight (15 days)", "Wedding week (±3 days)", "Next 7 days", "Next 15 days", "Custom"]
_COLORS = {  # background, text
    KIND_FUNCTION: ("#8b1e3f", "#ffffff"),
    KIND_PLAN: ("#ede9fe", "#4c1d95"),
    KIND_TASK: ("#dbeafe", "#1e3a8a"),
    KIND_PAYMENT: ("#dcfce7", "#14532d"),
    "Overdue": ("#fee2e2", "#991b1b"),
    "Done": ("#e5e7eb", "#6b7280"),
}
_ICONS = {KIND_FUNCTION: "🪔", KIND_PLAN: "🎵", KIND_TASK: "✅", KIND_PAYMENT: "💳"}


def _side(row):
    raw = str(row.get("side") or "").strip().lower()
    return raw if raw in ("bride", "groom") else "shared"


def _event(when, kind, title, **extra):
    base = {"date": when, "kind": kind, "title": title, "time": "", "side": "shared", "status": "", "owner": "",
            "priority": "", "category": "", "event": "", "detail": ""}
    base.update(extra)
    return base


def build_calendar_events(functions, tasks, payments, cues=(), today=None):
    """Normalise functions, tasks, payments and event-plan cues into one list of dated items."""
    today = today or date.today()
    events, dates_by_event = [], {}
    for f in functions:
        when = parse_date(f.get("event_date"))
        name = str(first_value(f, "name", "function_event", default="")).strip()
        if when and name:
            dates_by_event.setdefault(_canon(name), when)
            events.append(_event(when, KIND_FUNCTION, name, time=str(f.get("event_time") or ""), side=_side(f),
                                 event=name, detail=str(f.get("venue") or "")))
    for c in cues:
        when = dates_by_event.get(_canon(c.get("event")))
        title = str(c.get("title") or "").strip()
        if when and title:
            kind = str(c.get("kind") or "Other")
            cue = f" (starts {c['cue']})" if c.get("cue") else ""
            events.append(_event(when, KIND_PLAN, f"{kind}: {title}{cue}", time=str(c.get("time_slot") or ""),
                                 side=_side(c), status="Done" if c.get("done") else "", owner=str(c.get("person") or ""),
                                 event=str(c.get("event") or ""), detail=str(c.get("notes") or ""),
                                 category=kind if kind in CUE_KINDS else "Other"))
    for t in tasks:
        when = parse_date(t.get("due_date"))
        title = str(t.get("title") or "").strip()
        if when and title:
            status = "Done" if is_done(t) else ("Overdue" if when < today else "Open")
            events.append(_event(when, KIND_TASK, title, side=_side(t), status=status,
                                 owner=str(t.get("owner") or ""), priority=str(t.get("priority") or ""),
                                 category=str(t.get("category") or ""), detail=str(t.get("category") or "")))
    for p in payments:
        when = parse_date(p.get("payment_date"))
        if when:
            payee = str(p.get("payee") or "Payment").strip()
            events.append(_event(when, KIND_PAYMENT, f"{payee} ₹{to_int(p.get('amount')):,}", side=_side(p),
                                 detail=str(p.get("status") or "")))
    return sorted(events, key=_sequence_key)


def _sequence_key(e):
    """Timed items first (by clock time), then untimed: functions, plan, tasks, payments."""
    minutes = _time_key(e["time"])
    return (e["date"], minutes if minutes < 9998 else 9998, KINDS.index(e["kind"]), e["title"].lower())


def filter_events(events, kinds=None, sides=None, statuses=None, owners=None, priorities=None, categories=None,
                  event_names=None, query="", start=None, end=None, hide_done=False):
    """Status/owner/priority/category narrow tasks, event picks narrow functions and event-plan items;
    other kinds are unaffected by those. Empty selections mean 'no restriction'."""
    query = (query or "").strip().lower()
    wanted_events = {_canon(n) for n in (event_names or [])}
    out = []
    for e in events:
        if kinds and e["kind"] not in kinds:
            continue
        if sides and e["side"] not in sides:
            continue
        if start and e["date"] < start or end and e["date"] > end:
            continue
        if hide_done and e["status"] == "Done":
            continue
        if e["kind"] == KIND_TASK:
            if statuses and e["status"] not in statuses:
                continue
            if owners and e["owner"] not in owners:
                continue
            if priorities and e["priority"] not in priorities:
                continue
            if categories and e["category"] not in categories:
                continue
        if e["kind"] in (KIND_FUNCTION, KIND_PLAN) and wanted_events and _canon(e["event"]) not in wanted_events:
            continue
        if query and query not in f"{e['title']} {e['detail']} {e['owner']} {e['event']}".lower():
            continue
        out.append(e)
    return out


def window_bounds(preset, wedding_day, today, custom=None):
    anchor = wedding_day or today
    if preset == "Wedding fortnight (15 days)":
        return anchor - timedelta(days=10), anchor + timedelta(days=4)
    if preset == "Wedding week (±3 days)":
        return anchor - timedelta(days=3), anchor + timedelta(days=3)
    if preset == "Next 7 days":
        return today, today + timedelta(days=6)
    if preset == "Next 15 days":
        return today, today + timedelta(days=14)
    if custom and len(custom) == 2:
        return custom[0], custom[1]
    return today, today + timedelta(days=14)


def _day_tag(day, wedding_day):
    if not wedding_day:
        return ""
    delta = (day - wedding_day).days
    if delta == 0:
        return "💍 Wedding day"
    return f"D{'-' if delta < 0 else '+'}{abs(delta)}"


def sequence_html(events, start, end, wedding_day=None, today=None, hide_empty=True):
    """One row per day: date badge on the left, that day's items in time order on the right."""
    today = today or date.today()
    by_day = {}
    for e in events:
        by_day.setdefault(e["date"], []).append(e)
    rows = []
    day = start
    while day <= end:
        items = by_day.get(day, [])
        if items or not hide_empty:
            is_wedding, is_today = day == wedding_day, day == today
            badge_bg = "#8b1e3f" if is_wedding else ("#f59e0b" if is_today else "#fff2e6")
            badge_fg = "#fff" if is_wedding or is_today else "#5b2a1a"
            past = "opacity:0.6;" if day < today else ""
            tag = _day_tag(day, wedding_day) + (" · Today" if is_today else "")
            lines = []
            for e in items:
                key = e["status"] if e["status"] in ("Overdue", "Done") else e["kind"]
                bg, fg = _COLORS[key]
                strike = "text-decoration:line-through;" if e["status"] == "Done" else ""
                when = (f'<b style="display:inline-block;min-width:62px;">{html.escape(e["time"])}</b>'
                        if e["time"] else '<span style="display:inline-block;min-width:62px;color:#999;">—</span>')
                meta = " · ".join(x for x in (e["category"] if e["kind"] == KIND_TASK else e["detail"], e["owner"],
                                              e["priority"] if e["priority"] not in ("", "Medium") else "") if x)
                meta_html = f'<span style="opacity:0.75;"> — {html.escape(meta)}</span>' if meta else ""
                lines.append(f'<div style="background:{bg};color:{fg};{strike}border-radius:4px;padding:2px 6px;margin:2px 0;'
                             f'font-size:12.5px;line-height:1.35;">{when}{_ICONS[e["kind"]]} {html.escape(e["title"])}{meta_html}</div>')
            body = "".join(lines) or '<div style="color:#aaa;font-size:12px;padding:3px 6px;">Nothing scheduled</div>'
            rows.append(
                f'<div style="display:flex;gap:8px;margin:0 0 6px 0;{past}">'
                f'<div style="flex:0 0 92px;background:{badge_bg};color:{badge_fg};border-radius:6px;padding:4px 6px;'
                f'font-size:12px;text-align:center;line-height:1.3;"><b>{day.strftime("%a %d %b")}</b><br>'
                f'<span style="font-size:11px;">{html.escape(tag)}</span></div><div style="flex:1;min-width:0;">{body}</div></div>')
        day += timedelta(days=1)
    return "".join(rows) or '<div style="color:#888;">No days in this window match your filters.</div>'


def events_to_ics(events, name="Wedding Plan"):
    def esc(text):
        return str(text).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", " ")

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{esc(name)}//EN", "CALSCALE:GREGORIAN"]
    for i, e in enumerate(events):
        summary = f"{e['title']}" + (f" ({e['time']})" if e["time"] else "")
        lines += ["BEGIN:VEVENT", f"UID:{e['date']:%Y%m%d}-{i}@wedding-planner",
                  f"DTSTAMP:{date.today():%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{e['date']:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{e['date'] + timedelta(days=1):%Y%m%d}", f"SUMMARY:{esc(summary)}",
                  f"DESCRIPTION:{esc(' • '.join(x for x in (e['kind'], e['detail'], e['owner']) if x))}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def render_calendar(*, functions, tasks, payments, cues=(), wedding_day=None):
    st.markdown("### 🗓️ Wedding Sequence")
    st.caption("Day-by-day, in order — functions, event details (songs, timings), to-dos and payments. "
               "Defaults to the wedding fortnight.")
    today = date.today()
    events = build_calendar_events(functions, tasks, payments, cues, today)
    if not events:
        st.info("Nothing dated yet. Add a function date, a task due date or a payment date to see it here.")
        return

    c1, c2, c3 = st.columns([2, 2, 2])
    preset = c1.selectbox("Window", WINDOWS, key="cal_window")
    custom = None
    if preset == "Custom":
        custom = c2.date_input("Dates", value=(today, today + timedelta(days=14)), key="cal_custom")
    kinds = c3.multiselect("Show", KINDS, default=KINDS, key="cal_kinds")
    start, end = window_bounds(preset, wedding_day, today, custom)

    t1, t2, t3, t4 = st.columns([3, 2, 2, 2])
    query = t1.text_input("Search", key="cal_query", placeholder="title, venue, owner, song…")
    sides = t2.multiselect("Side", ["bride", "groom", "shared"], key="cal_sides", format_func=str.capitalize)
    hide_empty = t3.toggle("Hide empty days", value=True, key="cal_hide_empty")
    hide_done = t4.toggle("Hide done", value=False, key="cal_hide_done")

    with st.expander("More filters (events, task owner / status / priority / domain)"):
        m1, m2 = st.columns(2)
        event_names = m1.multiselect("Event", sorted({e["event"] for e in events if e["event"]}), key="cal_events",
                                     help="Narrows functions and their event details only.")
        statuses = m2.multiselect("Task status", TASK_STATUSES, key="cal_status")
        n1, n2, n3 = st.columns(3)
        owners = n1.multiselect("Task owner", sorted({e["owner"] for e in events if e["kind"] == KIND_TASK and e["owner"]}), key="cal_owner")
        priorities = n2.multiselect("Task priority", sorted({e["priority"] for e in events if e["priority"]}), key="cal_priority")
        categories = n3.multiselect("Task domain", sorted({e["category"] for e in events if e["kind"] == KIND_TASK and e["category"]}), key="cal_domain")

    filtered = filter_events(events, kinds, sides, statuses, owners, priorities, categories, event_names, query,
                             start, end, hide_done)
    overdue_before = sum(1 for e in events if e["status"] == "Overdue" and e["date"] < start)
    st.caption(f"{start.strftime('%d %b')} – {end.strftime('%d %b %Y')} • {len(filtered)} item(s)"
               + (f" • ⚠️ {overdue_before} overdue task(s) from before this window" if overdue_before else ""))
    with st.container(height=480):
        st.markdown(sequence_html(filtered, start, end, wedding_day, today, hide_empty), unsafe_allow_html=True)

    if filtered:
        st.download_button("⬇️ Add to phone calendar (.ics)", events_to_ics(filtered).encode("utf-8"),
                           "wedding_plan.ics", "text/calendar", key="cal_ics",
                           help="Exports the items matching your filters and window.")
