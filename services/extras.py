"""Attire planner and Lifafa Khatabook tabs (rendered from app.py)."""
from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

ATTIRE_STATUS = ["Have it", "Need to buy", "Ordered / Stitching", "Bought"]
ATTIRE_CATEGORY = ["Attire", "Accessories", "Footwear", "Jewellery", "Other"]
ATTIRE_SUGGESTIONS = {
    "Bride": ["Nauvari saree", "Nath", "Bindi / Chandrakor", "Mundavalya", "Green bangles (chuda)", "Bridal footwear"],
    "Groom": ["Sherwani / Dhoti-kurta", "Pheta / Safa", "Kilangi / Stole", "Mojdi / Juttis", "Wedding band"],
}
ATTIRE_COLS = ["event", "person", "category", "item", "status", "budget", "shop", "notes"]


def _money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


def _num(series):
    return pd.to_numeric(series, errors="coerce").fillna(0)


def _xlsx(df, sheet):
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet, index=False)
    return buffer.getvalue()


def _table_missing(table, err):
    st.error(f"Could not load `{table}`: {err}")
    st.info("Run the latest `database/schema.sql` in the Supabase SQL Editor to create this table, then refresh.")


def _target_side(side):
    return side if side in ("bride", "groom") else "common"


def render_attire(*, rows_loader, insert_row, update_row, delete_row, is_configured, side, event_names, wedding_id):
    st.markdown("### 👗 Attire & Accessories")
    st.caption("Plan what each person wears for every event, and track what you already have vs. what still needs buying.")
    try:
        rows = rows_loader() if is_configured() else []
    except Exception as err:
        _table_missing("attire", err)
        return

    events = list(event_names) or ["Haldi", "Sangeet", "Shaadi", "Reception"]
    st.markdown("**➕ Add an event outfit** — pick the event and person once, then list every item "
                "(outfit, accessories, footwear…) in the table. Use the last empty row to add more.")
    blank = pd.DataFrame({"Item": pd.Series(dtype="str"), "Type": pd.Series(dtype="str"),
                          "Status": pd.Series(dtype="str"), "Cost (₹)": pd.Series(dtype="float"),
                          "Shop / Tailor": pd.Series(dtype="str"), "Notes": pd.Series(dtype="str")})
    with st.form("attire_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        event = c1.selectbox("Event", events + ["Other"])
        person = c2.text_input("For (person)", placeholder="Bride, Groom, Mom, Sister…")
        new_items = st.data_editor(
            blank, num_rows="dynamic", hide_index=True, use_container_width=True, key="attire_new_items",
            column_config={
                "Item": st.column_config.TextColumn(required=True),
                "Type": st.column_config.SelectboxColumn(options=ATTIRE_CATEGORY, default="Attire"),
                "Status": st.column_config.SelectboxColumn(options=ATTIRE_STATUS, default="Need to buy"),
                "Cost (₹)": st.column_config.NumberColumn(min_value=0, step=500, default=0),
            })
        submitted = st.form_submit_button("➕ Save all items")
    if submitted and is_configured():
        saved, failed = 0, None
        for _, r in new_items.iterrows():
            name = str(r["Item"] or "").strip()
            if not name or name == "nan":
                continue
            try:
                insert_row("attire", {
                    "wedding_id": wedding_id, "side": _target_side(side), "event": event,
                    "person": person.strip(), "category": r["Type"] if isinstance(r["Type"], str) else "Attire",
                    "item": name, "status": r["Status"] if isinstance(r["Status"], str) else "Need to buy",
                    "budget": float(r["Cost (₹)"]) if pd.notna(r["Cost (₹)"]) else 0,
                    "shop": str(r["Shop / Tailor"] or "").replace("nan", "").strip(),
                    "notes": str(r["Notes"] or "").replace("nan", "").strip(),
                })
                saved += 1
            except Exception as err:
                failed = err
                break
        if failed:
            st.error(f"Could not save: {getattr(failed, 'message', None) or failed}")
            st.info("Re-run the latest `database/schema.sql` in the Supabase SQL Editor "
                    "(it adds any missing columns and refreshes the API cache), then try again.")
        elif saved:
            st.rerun()
        else:
            st.warning("Add at least one item name before saving.")

    if not rows:
        st.info("No attire added yet. Add your first item above.")
        with st.expander("💡 Ideas for a Maharashtrian wedding"):
            for who, items in ATTIRE_SUGGESTIONS.items():
                st.write(f"**{who}:** " + ", ".join(items))
        return

    df = pd.DataFrame(rows)
    for col, default in (("event", ""), ("person", ""), ("category", "Attire"), ("item", ""),
                         ("status", "Need to buy"), ("budget", 0), ("shop", ""), ("notes", "")):
        if col not in df.columns:
            df[col] = default
    for col in ("event", "person", "shop", "notes"):
        df[col] = df[col].fillna("").astype(str)
    df["budget"] = _num(df["budget"])
    df["status"] = df["status"].where(df["status"].isin(ATTIRE_STATUS), "Need to buy")
    df["event"] = df["event"].replace("", "Unassigned")

    total = len(df)
    ready = int(df["status"].isin(["Have it", "Bought"]).sum())
    to_buy = df[df["status"] == "Need to buy"]
    k = st.columns(5)
    k[0].metric("🧺 Total items", total)
    k[1].metric("✅ Ready", ready, delta=f"{int(ready / total * 100)}% done", delta_color="off")
    k[2].metric("🛍️ Still to buy", len(to_buy))
    k[3].metric("🧵 Ordered / stitching", int((df["status"] == "Ordered / Stitching").sum()))
    k[4].metric("💸 Pending spend", _money(to_buy["budget"].sum()), help="Cost of items marked 'Need to buy'.")

    by_event = (df.assign(Ready=df["status"].isin(["Have it", "Bought"]))
                .groupby("event").agg(Items=("item", "count"), Ready=("Ready", "sum"), Cost=("budget", "sum"))
                .reset_index())
    by_event["To do"] = by_event["Items"] - by_event["Ready"]
    by_event["Cost"] = by_event["Cost"].map(_money)
    with st.expander("📊 Readiness by event", expanded=True):
        st.dataframe(by_event.rename(columns={"event": "Event"}), hide_index=True, use_container_width=True)

    icons = {"Have it": "✅", "Bought": "✅", "Ordered / Stitching": "🧵", "Need to buy": "🛍️"}
    st.markdown("#### 🗂️ Event cards")
    for ev, grp in df.groupby("event", sort=False):
        ready_n = int(grp["status"].isin(["Have it", "Bought"]).sum())
        with st.container(border=True):
            st.markdown(f"**{ev}** — {ready_n}/{len(grp)} ready • {_money(grp['budget'].sum())}")
            for person, pg in grp.groupby(grp["person"].replace("", "Everyone"), sort=False):
                st.caption(f"👤 {person}")
                st.markdown("\n".join(
                    f"- {icons[r.status]} {r.item} *({r.category}, {r.status})*"
                    + (f" — {_money(r.budget)}" if r.budget else "") + (f" • {r.shop}" if r.shop else "")
                    for r in pg.itertuples()))

    f1, f2, f3 = st.columns(3)
    ev_f = f1.multiselect("Event", sorted(df["event"].unique()), key="attire_f_event")
    st_f = f2.multiselect("Status", ATTIRE_STATUS, key="attire_f_status")
    pe_f = f3.multiselect("Person", sorted(p for p in df["person"].unique() if p), key="attire_f_person")
    view = df
    if ev_f:
        view = view[view["event"].isin(ev_f)]
    if st_f:
        view = view[view["status"].isin(st_f)]
    if pe_f:
        view = view[view["person"].isin(pe_f)]

    grid = view[ATTIRE_COLS].reset_index(drop=True)
    grid.columns = ["Event", "Person", "Type", "Item", "Status", "Cost (₹)", "Shop / Tailor", "Notes"]
    grid["Delete"] = False
    edited = st.data_editor(
        grid, hide_index=True, use_container_width=True, key="attire_editor",
        column_config={
            "Status": st.column_config.SelectboxColumn(options=ATTIRE_STATUS, required=True),
            "Type": st.column_config.SelectboxColumn(options=ATTIRE_CATEGORY),
            "Cost (₹)": st.column_config.NumberColumn(min_value=0, step=500, format="₹%d"),
        })
    if st.button("💾 Save attire changes", key="attire_save"):
        ids = view["id"].tolist()
        for pos in range(len(grid)):
            new, old = edited.iloc[pos], grid.iloc[pos]
            if new["Delete"]:
                delete_row("attire", ids[pos])
            elif not new.equals(old):
                update_row("attire", ids[pos], {
                    "event": new["Event"], "person": new["Person"], "category": new["Type"], "item": new["Item"],
                    "status": new["Status"], "budget": float(new["Cost (₹)"] or 0),
                    "shop": new["Shop / Tailor"], "notes": new["Notes"],
                })
        st.success("Attire updated.")
        st.rerun()

    export = grid.drop(columns=["Delete"])
    d1, d2, d3 = st.columns(3)
    d1.download_button("⬇️ Full plan (Excel)", _xlsx(df[ATTIRE_COLS].rename(columns=str.title), "Attire"),
                       "attire_plan.xlsx", key="attire_dl_all")
    d2.download_button("⬇️ Shopping list (CSV)",
                       to_buy[["event", "person", "item", "budget", "shop"]].to_csv(index=False).encode("utf-8-sig"),
                       "attire_shopping_list.csv", "text/csv", key="attire_dl_buy", disabled=to_buy.empty)
    d3.download_button("⬇️ Current view (CSV)", export.to_csv(index=False).encode("utf-8-sig"),
                       "attire_view.csv", "text/csv", key="attire_dl_view")


def render_lifafa(*, rows_loader, insert_row, update_row, delete_row, is_configured, side, event_names, wedding_id):
    st.markdown("### 🧧 Lifafa Khatabook")
    st.caption("Record who gave how much shagun, from where. Handy for returning vyavahar at their functions.")
    try:
        rows = rows_loader() if is_configured() else []
    except Exception as err:
        _table_missing("lifafa", err)
        return

    events = list(event_names) or ["Shaadi", "Reception"]
    with st.form("lifafa_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        giver = c1.text_input("Name *", placeholder="Who gave the lifafa")
        place = c2.text_input("Place / City", placeholder="e.g., Pune")
        amount = c3.number_input("Shagun amount (₹) *", min_value=0.0, step=101.0)
        c4, c5, c6 = st.columns(3)
        event = c4.selectbox("Event", events + ["Other"])
        received_on = c5.date_input("Received on", value=date.today())
        notes = c6.text_input("Notes", placeholder="e.g., cash + gift")
        if st.form_submit_button("➕ Add lifafa") and giver.strip() and amount > 0 and is_configured():
            insert_row("lifafa", {
                "wedding_id": wedding_id, "side": _target_side(side),
                "giver_name": giver.strip(), "place": place.strip(), "amount": amount, "event": event,
                "received_on": received_on.isoformat(), "notes": notes.strip(),
            })
            st.rerun()

    if not rows:
        st.info("No lifafa recorded yet. Add the first one above.")
        return

    df = pd.DataFrame(rows)
    for col, default in (("giver_name", ""), ("place", ""), ("amount", 0), ("event", ""), ("received_on", None), ("notes", "")):
        if col not in df.columns:
            df[col] = default
    for col in ("giver_name", "place", "event", "notes"):
        df[col] = df[col].fillna("").astype(str)
    df["amount"] = _num(df["amount"])
    df["event"] = df["event"].replace("", "Unspecified")

    n = len(df)
    top = df.loc[df["amount"].idxmax()]
    k = st.columns(5)
    k[0].metric("💰 Total shagun", _money(df["amount"].sum()))
    k[1].metric("🧧 Lifafas", n)
    k[2].metric("📈 Average", _money(df["amount"].mean()))
    k[3].metric("🏆 Highest", _money(top["amount"]), delta=top["giver_name"], delta_color="off")
    k[4].metric("📍 Places", df.loc[df["place"] != "", "place"].str.lower().nunique())

    g1, g2 = st.columns(2)
    by_place = df[df["place"] != ""].groupby("place")["amount"].sum().sort_values(ascending=False).head(10)
    if not by_place.empty:
        g1.caption("Top places by shagun")
        g1.bar_chart(by_place)
    g2.caption("Shagun by event")
    g2.bar_chart(df.groupby("event")["amount"].sum())

    q = st.text_input("🔍 Search name / place", key="lifafa_search")
    view = df
    if q.strip():
        view = view[view["giver_name"].str.contains(q, case=False, regex=False)
                    | view["place"].str.contains(q, case=False, regex=False)]

    grid = view[["giver_name", "place", "amount", "event", "received_on", "notes"]].reset_index(drop=True)
    grid["received_on"] = pd.to_datetime(grid["received_on"], errors="coerce").dt.date
    grid.columns = ["Name", "Place", "Amount (₹)", "Event", "Received on", "Notes"]
    grid["Delete"] = False
    edited = st.data_editor(
        grid, hide_index=True, use_container_width=True, key="lifafa_editor",
        column_config={
            "Amount (₹)": st.column_config.NumberColumn(min_value=0, step=101, format="₹%d"),
            "Received on": st.column_config.DateColumn(),
        })
    st.caption(f"Showing {len(view)} of {n} • Total in view: **{_money(view['amount'].sum())}**")
    if st.button("💾 Save lifafa changes", key="lifafa_save"):
        ids = view["id"].tolist()
        for pos in range(len(grid)):
            new, old = edited.iloc[pos], grid.iloc[pos]
            if new["Delete"]:
                delete_row("lifafa", ids[pos])
            elif not new.equals(old):
                received = new["Received on"]
                update_row("lifafa", ids[pos], {
                    "giver_name": new["Name"], "place": new["Place"], "amount": float(new["Amount (₹)"] or 0),
                    "event": new["Event"], "notes": new["Notes"],
                    "received_on": received.isoformat() if pd.notna(received) else None,
                })
        st.success("Lifafa book updated.")
        st.rerun()

    export = grid.drop(columns=["Delete"])
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Download Excel", _xlsx(export, "Lifafa"), "lifafa_khatabook.xlsx", key="lifafa_dl_xlsx")
    d2.download_button("⬇️ Download CSV", export.to_csv(index=False).encode("utf-8-sig"),
                       "lifafa_khatabook.csv", "text/csv", key="lifafa_dl_csv")
