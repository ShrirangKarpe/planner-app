"""Teams-style calendar (month / week / agenda) with filters for the Plan page."""
import calendar
import html
from datetime import date, timedelta

import streamlit as st

from services.helpers import first_value, is_done, parse_date, to_int

KIND_FUNCTION, KIND_TASK, KIND_PAYMENT = "Functions", "Tasks", "Payments"
KINDS = [KIND_FUNCTION, KIND_TASK, KIND_PAYMENT]
TASK_STATUSES = ["Open", "Overdue", "Done"]
_COLORS = {  # background, text
    KIND_FUNCTION: ("#8b1e3f", "#ffffff"),
    KIND_TASK: ("#dbeafe", "#1e3a8a"),
    KIND_PAYMENT: ("#dcfce7", "#14532d"),
    "Overdue": ("#fee2e2", "#991b1b"),
    "Done": ("#e5e7eb", "#6b7280"),
}
_ICONS = {KIND_FUNCTION: "🪔", KIND_TASK: "✅", KIND_PAYMENT: "💳"}


def _side(row):
    raw = str(row.get("side") or "").strip().lower()
    return raw if raw in ("bride", "groom") else "shared"


def build_calendar_events(functions, tasks, payments, today=None):
    """Normalise functions, tasks and payments into one list of dated calendar events."""
    today = today or date.today()
    events = []
    for f in functions:
        when = parse_date(f.get("event_date"))
        name = str(first_value(f, "name", "function_event", default="")).strip()
        if when and name:
            events.append({"date": when, "kind": KIND_FUNCTION, "title": name, "time": str(f.get("event_time") or ""),
                           "side": _side(f), "status": "", "owner": "", "priority": "",
                           "detail": str(f.get("venue") or "")})
    for t in tasks:
        when = parse_date(t.get("due_date"))
        title = str(t.get("title") or "").strip()
        if when and title:
            done = is_done(t)
            status = "Done" if done else ("Overdue" if when < today else "Open")
            events.append({"date": when, "kind": KIND_TASK, "title": title, "time": "", "side": _side(t),
                           "status": status, "owner": str(t.get("owner") or ""),
                           "priority": str(t.get("priority") or ""), "detail": str(t.get("category") or "")})
    for p in payments:
        when = parse_date(p.get("payment_date"))
        if when:
            amount = to_int(p.get("amount"))
            payee = str(p.get("payee") or "Payment").strip()
            events.append({"date": when, "kind": KIND_PAYMENT, "title": f"{payee} ₹{amount:,}", "time": "",
                           "side": _side(p), "status": "", "owner": "", "priority": "",
                           "detail": str(p.get("status") or "")})
    return sorted(events, key=lambda e: (e["date"], e["kind"] != KIND_FUNCTION, e["title"].lower()))


def filter_events(events, kinds=None, sides=None, statuses=None, owners=None, priorities=None, query="",
                  start=None, end=None):
    """Status/owner/priority only narrow tasks; other event types are unaffected by them."""
    query = (query or "").strip().lower()
    out = []
    for e in events:
        if kinds and e["kind"] not in kinds:
            continue
        if sides and e["side"] not in sides:
            continue
        if start and e["date"] < start or end and e["date"] > end:
            continue
        if e["kind"] == KIND_TASK:
            if statuses and e["status"] not in statuses:
                continue
            if owners and e["owner"] not in owners:
                continue
            if priorities and e["priority"] not in priorities:
                continue
        if query and query not in f"{e['title']} {e['detail']} {e['owner']}".lower():
            continue
        out.append(e)
    return out


def _chip(e, compact=True):
    key = e["status"] if e["status"] in ("Overdue", "Done") else e["kind"]
    bg, fg = _COLORS[key]
    strike = "text-decoration:line-through;" if e["status"] == "Done" else ""
    time = f"{html.escape(e['time'])} " if e["time"] else ""
    label = f"{_ICONS[e['kind']]} {time}{html.escape(e['title'])}"
    tip = html.escape(" • ".join(x for x in (e["kind"], e["status"], e["detail"], e["owner"]) if x), quote=True)
    size = "11px" if compact else "13px"
    return (f'<div title="{tip}" style="background:{bg};color:{fg};{strike}border-radius:4px;padding:2px 5px;'
            f'margin:2px 0;font-size:{size};overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{label}</div>')


def month_grid_html(year, month, events, today=None, max_chips=3):
    today = today or date.today()
    by_day = {}
    for e in events:
        by_day.setdefault(e["date"], []).append(e)
    head = "".join(f'<th style="padding:6px;background:#fff2e6;border:1px solid #f1d5c0;font-size:12px;">{d}</th>'
                   for d in ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"))
    rows = []
    for week in calendar.Calendar(firstweekday=6).monthdatescalendar(year, month):
        cells = []
        for day in week:
            day_events = by_day.get(day, [])
            shown = "".join(_chip(e) for e in day_events[:max_chips])
            more = (f'<div style="font-size:11px;color:#8b1e3f;">+{len(day_events) - max_chips} more</div>'
                    if len(day_events) > max_chips else "")
            muted = "opacity:0.45;" if day.month != month else ""
            badge = ("background:#8b1e3f;color:#fff;border-radius:50%;padding:1px 6px;" if day == today else "")
            cells.append(f'<td style="vertical-align:top;border:1px solid #eadfd6;height:96px;width:14.28%;padding:3px;{muted}">'
                         f'<div style="font-size:12px;font-weight:600;margin-bottom:2px;"><span style="{badge}">{day.day}</span></div>'
                         f'{shown}{more}</td>')
        rows.append(f"<tr>{''.join(cells)}</tr>")
    return (f'<table style="width:100%;border-collapse:collapse;table-layout:fixed;"><tr>{head}</tr>'
            f'{"".join(rows)}</table>')


def week_grid_html(week_start, events, today=None):
    today = today or date.today()
    by_day = {}
    for e in events:
        by_day.setdefault(e["date"], []).append(e)
    cells = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        badge = "background:#8b1e3f;color:#fff;" if day == today else "background:#fff2e6;"
        body = "".join(_chip(e, compact=False) for e in by_day.get(day, [])) or '<div style="color:#aaa;font-size:12px;">—</div>'
        cells.append(f'<td style="vertical-align:top;border:1px solid #eadfd6;width:14.28%;padding:4px;min-height:220px;">'
                     f'<div style="{badge}border-radius:4px;padding:3px;font-size:12px;text-align:center;margin-bottom:4px;">'
                     f'{day.strftime("%a %d %b")}</div>{body}</td>')
    return f'<table style="width:100%;border-collapse:collapse;table-layout:fixed;"><tr>{"".join(cells)}</tr></table>'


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


def _normalise_anchor(view, value):
    """Month view anchors on the 1st of the month, week view on the Sunday that starts the week."""
    if view == "Month":
        return value.replace(day=1)
    if view == "Week":
        return value - timedelta(days=(value.weekday() + 1) % 7)
    return value


def _shift_anchor(view, direction):
    anchor = _normalise_anchor(view, st.session_state.get("cal_anchor") or date.today())
    if view == "Month":
        month_index = anchor.year * 12 + anchor.month - 1 + direction
        anchor = date(month_index // 12, month_index % 12 + 1, 1)
    else:
        anchor = anchor + timedelta(days=7 * direction)
    st.session_state["cal_anchor"] = anchor


def render_calendar(*, functions, tasks, payments):
    st.markdown("### 🗓️ Calendar")
    st.caption("Functions, checklist due dates and payments on one calendar. Use the filters to focus.")
    events = build_calendar_events(functions, tasks, payments)
    if not events:
        st.info("Nothing dated yet. Add a function date, a task due date or a payment date to see it here.")
        return

    view = st.radio("View", ["Month", "Week", "Agenda"], horizontal=True, key="cal_view")
    st.session_state.setdefault("cal_anchor", date.today())
    anchor = _normalise_anchor(view, st.session_state["cal_anchor"])

    with st.expander("🔎 Filters", expanded=True):
        f1, f2, f3 = st.columns(3)
        kinds = f1.multiselect("Show", KINDS, default=KINDS, key="cal_kinds")
        sides = f2.multiselect("Side", ["bride", "groom", "shared"], key="cal_sides",
                               format_func=lambda s: s.capitalize(), help="Leave empty to show all.")
        query = f3.text_input("Search", key="cal_query", placeholder="title, venue, owner…")
        g1, g2, g3 = st.columns(3)
        statuses = g1.multiselect("Task status", TASK_STATUSES, key="cal_status", help="Applies to tasks only.")
        owners = g2.multiselect("Task owner", sorted({e["owner"] for e in events if e["owner"]}), key="cal_owner")
        priorities = g3.multiselect("Task priority", sorted({e["priority"] for e in events if e["priority"]}),
                                    key="cal_priority")
        agenda_range = "All upcoming"
        if view == "Agenda":
            agenda_range = st.radio("Range", ["Next 7 days", "Next 30 days", "All upcoming", "Everything"],
                                    index=2, horizontal=True, key="cal_range")

    filtered = filter_events(events, kinds, sides, statuses, owners, priorities, query)

    nav = st.columns([1, 1, 1, 3])
    if view != "Agenda":
        nav[0].button("◀ Prev", key="cal_prev", on_click=_shift_anchor, args=(view, -1))
        nav[1].button("Today", key="cal_today", on_click=lambda: st.session_state.update(cal_anchor=date.today()))
        nav[2].button("Next ▶", key="cal_next", on_click=_shift_anchor, args=(view, 1))
        jump = nav[3].date_input("Jump to date", value=anchor, key=f"cal_jump_{view}_{anchor}")
        if _normalise_anchor(view, jump) != anchor:
            st.session_state["cal_anchor"] = jump
            st.rerun()

    today = date.today()
    if view == "Month":
        st.markdown(f"#### {anchor.strftime('%B %Y')}")
        st.markdown(month_grid_html(anchor.year, anchor.month, filtered, today), unsafe_allow_html=True)
        shown = [e for e in filtered if e["date"].year == anchor.year and e["date"].month == anchor.month]
        st.caption(f"{len(shown)} item(s) this month • hover a chip for details")
        st.markdown("##### This month, day by day")
        _list_events(shown)
    elif view == "Week":
        end = anchor + timedelta(days=6)
        st.markdown(f"#### {anchor.strftime('%d %b')} – {end.strftime('%d %b %Y')}")
        st.markdown(week_grid_html(anchor, filtered, today), unsafe_allow_html=True)
    else:
        start = today if agenda_range != "Everything" else None
        end = {"Next 7 days": today + timedelta(days=7), "Next 30 days": today + timedelta(days=30)}.get(agenda_range)
        rows = filter_events(filtered, start=start, end=end)
        st.caption(f"{len(rows)} item(s)")
        _list_events(rows)

    if filtered:
        st.download_button("⬇️ Add to phone calendar (.ics)", events_to_ics(filtered).encode("utf-8"),
                           "wedding_plan.ics", "text/calendar", key="cal_ics",
                           help="Exports the items matching your filters. Open the file to import into Google / Apple / Outlook.")


def _list_events(rows):
    if not rows:
        st.info("No items match these filters.")
        return
    current = None
    for e in rows:
        if e["date"] != current:
            current = e["date"]
            st.markdown(f"**{current.strftime('%a, %d %b %Y')}**")
        extras = " • ".join(x for x in (e["status"], e["detail"], e["owner"], e["priority"]) if x)
        when = f"🕒 {e['time']} " if e["time"] else ""
        st.markdown(f"- {_ICONS[e['kind']]} {when}{e['title']}" + (f"  \n  <sub>{html.escape(extras)}</sub>" if extras else ""),
                    unsafe_allow_html=True)
