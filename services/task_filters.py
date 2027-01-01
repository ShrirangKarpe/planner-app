"""Extra filters + sorting for the Master Checklist."""
from datetime import date, timedelta

import streamlit as st

from services.helpers import is_done, parse_date, sort_tasks_by_due

DUE_WINDOWS = ["Any time", "Overdue", "Today", "Next 7 days", "Next 15 days", "Wedding fortnight", "No due date"]
STATUSES = ["Not Started", "In Progress", "Done"]
SORTS = ["Due date (soonest)", "Priority (urgent first)", "Owner (A–Z)", "Domain (A–Z)"]
_PRIORITY_RANK = {"urgent": 0, "high": 1, "medium": 2, "low": 3}


def task_status(task):
    if is_done(task):
        return "Done"
    return task.get("status") if task.get("status") in STATUSES else "Not Started"


def _in_window(task, window, today, wedding_day):
    due = parse_date(task.get("due_date"))
    if window == "Any time":
        return True
    if window == "No due date":
        return due is None
    if due is None:
        return False
    if window == "Overdue":
        return due < today and not is_done(task)
    if window == "Today":
        return due == today
    if window == "Next 7 days":
        return today <= due <= today + timedelta(days=7)
    if window == "Next 15 days":
        return today <= due <= today + timedelta(days=15)
    if window == "Wedding fortnight":
        anchor = wedding_day or today
        return anchor - timedelta(days=10) <= due <= anchor + timedelta(days=4)
    return True


def filter_tasks(tasks, query="", owners=None, categories=None, priorities=None, statuses=None,
                 window="Any time", sort="Due date (soonest)", today=None, wedding_day=None):
    """Empty selections mean 'no restriction'. Returns a new, sorted list."""
    today = today or date.today()
    query = (query or "").strip().lower()
    out = []
    for t in tasks:
        if owners and str(t.get("owner") or "Unassigned") not in owners:
            continue
        if categories and str(t.get("category") or "General") not in categories:
            continue
        if priorities and str(t.get("priority") or "Medium") not in priorities:
            continue
        if statuses and task_status(t) not in statuses:
            continue
        if not _in_window(t, window, today, wedding_day):
            continue
        if query and query not in f"{t.get('title', '')} {t.get('owner', '')} {t.get('category', '')}".lower():
            continue
        out.append(t)
    if sort == "Priority (urgent first)":
        return sorted(sort_tasks_by_due(out), key=lambda t: _PRIORITY_RANK.get(str(t.get("priority") or "medium").lower(), 2))
    if sort == "Owner (A–Z)":
        return sorted(sort_tasks_by_due(out), key=lambda t: str(t.get("owner") or "zzz").lower())
    if sort == "Domain (A–Z)":
        return sorted(sort_tasks_by_due(out), key=lambda t: str(t.get("category") or "zzz").lower())
    return sort_tasks_by_due(out)


def render_task_filters(tasks, wedding_day=None):
    """Compact filter bar; returns the filtered + sorted tasks."""
    owners = sorted({str(t.get("owner") or "Unassigned") for t in tasks})
    categories = sorted({str(t.get("category") or "General") for t in tasks})
    priorities = [p for p in ("Urgent", "High", "Medium", "Low") if any(str(t.get("priority") or "Medium") == p for t in tasks)]
    with st.expander("🔎 Filter & sort", expanded=False):
        a, b, c = st.columns([2, 2, 2])
        query = a.text_input("Search", key="tf_query", placeholder="task, owner or domain")
        window = b.selectbox("Due", DUE_WINDOWS, key="tf_window")
        sort = c.selectbox("Sort by", SORTS, key="tf_sort")
        d, e, f, g = st.columns(4)
        sel_owners = d.multiselect("Owner", owners, key="tf_owners")
        sel_cats = e.multiselect("Domain", categories, key="tf_cats")
        sel_prios = f.multiselect("Priority", priorities, key="tf_prios")
        sel_status = g.multiselect("Status", STATUSES, key="tf_status")
    active = any([query, window != "Any time", sort != SORTS[0], sel_owners, sel_cats, sel_prios, sel_status])
    result = filter_tasks(tasks, query, sel_owners, sel_cats, sel_prios, sel_status, window, sort, wedding_day=wedding_day)
    if active:
        st.caption(f"🔎 Filters active — {len(result)} of {len(tasks)} task(s) match.")
    return result
