# import streamlit as st
# from datetime import date, datetime
# import pandas as pd
# from services.supabase_client import get_client, is_configured
# import re

# # Helper function for phone number validation
# def validate_phone_number(phone_str):
#     """Validates that the phone number contains only digits, spaces, hyphens, or plus signs, 
#     and has a reasonable length (e.g., 10 digits for standard mobile numbers)."""
#     if not phone_str:
#         return True # Optional/empty check handled separately if required
#     # Strip spaces and common symbols to check digit count
#     digits_only = re.sub(r'\D', '', phone_str)
#     # Check if length is appropriate (e.g., 10 digits for local, up to 12-13 with country code)
#     if len(digits_only) < 10 or len(digits_only) > 15:
#         return False
#     return True

# # Helper function for Indian Numbering System (Lakhs, Crores)
# def number_to_indian_words(num):
#     """Converts a number into words using the Indian numbering system (Lakhs, Crores)."""
#     if num is None or num == 0:
#         return "Zero rupees"
    
#     try:
#         num = float(num)
#     except (ValueError, TypeError):
#         return ""

#     if num < 0:
#         return "Minus " + number_to_indian_words(abs(num))

#     # Convert to integer for formatting if it's a whole number, otherwise keep decimal
#     if num.is_integer():
#         n = int(num)
#     else:
#         n = round(num, 2)

#     def helper(n):
#         if n == 0:
#             return ""
#         elif n < 20:
#             words = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
#                      "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
#             return words[n]
#         elif n < 100:
#             tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
#             return tens[n // 10] + (" " + helper(n % 10) if n % 10 != 0 else "")
#         elif n < 1000:
#             return helper(n // 100) + " Hundred" + (" and " + helper(n % 100) if n % 100 != 0 else "")
#         elif n < 100000:
#             return helper(n // 1000) + " Thousand" + (" " + helper(n % 1000) if n % 1000 != 0 else "")
#         elif n < 10000000:
#             return helper(n // 100000) + " Lakh" + (" " + helper(n % 100000) if n % 100000 != 0 else "")
#         else:
#             return helper(n // 10000000) + " Crore" + (" " + helper(n % 10000000) if n % 10000000 != 0 else "")

#     result = helper(n)
#     return f"{result.strip()} Rupees Only"

# # =========================================================
# # MONEY INPUT WITH AMOUNT IN WORDS
# # =========================================================

# def money_input_with_words(
#     container,
#     label,
#     value=0.0,
#     min_value=0.0,
#     step=1000.0,
#     key=None,
#     help_text=None,
# ):
#     """
#     Reusable money input component.

#     Shows:
#     1. Numeric amount input
#     2. Amount converted to Indian Rupees in words

#     Example:
#     ₹1,25,000
#     One Lakh Twenty Five Thousand Rupees Only
#     """

#     amount = container.number_input(
#         label,
#         min_value=min_value,
#         step=step,
#         value=value,
#         key=key,
#         help=help_text,
#     )

#     amount = float(amount)

#     if amount > 0:

#         words = number_to_indian_words(amount)

#         container.markdown(
#             f"""
#             <div style="
#                 margin-top: -8px;
#                 margin-bottom: 12px;
#                 padding: 8px 12px;
#                 border-radius: 8px;
#                 background-color: rgba(49, 51, 63, 0.08);
#                 border-left: 4px solid #4CAF50;
#                 font-size: 14px;
#                 line-height: 1.5;
#             ">
#                 💬 <strong>In Words:</strong><br>
#                 {words}
#             </div>
#             """,
#             unsafe_allow_html=True,
#         )

#     else:

#         container.caption(
#             "💬 In Words: Zero Rupees Only"
#         )

#     return amount

# from services.data import (
#     list_rows, insert_row, update_row, delete_row, count_rows,
#     wedding_date, wedding_name
# )

# st.set_page_config(
#     page_title="Our Wedding",
#     page_icon="💍",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# # ---------- Theme ----------
# st.markdown("""
# <style>
# :root { --ivory:#fbf7f0; --maroon:#7b263a; --saffron:#d9822b; --green:#4d6b57; --gold:#b28a3b; }
# .stApp { background: var(--ivory); }
# [data-testid="stSidebar"] { background: #f4eadc; }
# .hero {
#     padding: 1.4rem 1.6rem; border-radius: 24px;
#     background: linear-gradient(135deg,#fffaf2,#f4e4d0);
#     border: 1px solid #ead7bf; margin-bottom: 1rem;
# }
# .hero h1 { color: var(--maroon); margin-bottom: .2rem; }
# .card {
#     padding: 1rem; border-radius: 18px; background: white;
#     border: 1px solid #eadfce; box-shadow: 0 4px 18px rgba(70,40,20,.05);
# }
# .small { color:#6b625a; font-size:.9rem; }
# </style>
# """, unsafe_allow_html=True)

# # ---------- Config & Sidebar Profile Switcher ----------
# if "wedding_id" not in st.session_state:
#     st.session_state.wedding_id = "default-wedding"

# wd = wedding_date()
# days_left = max((wd - date.today()).days, 0)
# name = wedding_name()

# st.sidebar.title("💍 Wedding Planner")
# st.sidebar.caption(f"{wd.strftime('%d %B %Y')} • {days_left} days to go")

# st.sidebar.markdown("---")
# st.sidebar.subheader("💒 Profile Switcher")
# selected_profile = st.sidebar.radio("View Side", ["Bride", "Groom", "Both (Shared)"], horizontal=False)
# st.session_state.selected_side = selected_profile.lower().split()[0]  # 'bride', 'groom', or 'both'

# st.sidebar.markdown("---")
# page = st.sidebar.radio(
#     "Navigate",
#     ["🏠 Home", "📅 Plan", "👥 People", "💰 Money", "📞 Vendors",
#      "💍 Personal Prep", "🪔 Rituals", "🎪 Logistics", "📋 Info, Stays & Memories"]
# )

# if not is_configured():
#     st.warning("Supabase is not configured yet. The app UI is available, but database operations are disabled. Follow README.md to configure it.")

# def safe_count(table):
#     try:
#         return count_rows(table, st.session_state.wedding_id)
#     except Exception:
#         return 0

# def filter_by_side(rows):
#     """Helper to filter rows based on session profile state."""
#     if not rows:
#         return []
#     side_mode = st.session_state.get("selected_side", "bride")
#     if side_mode == "both":
#         return rows
    
#     filtered = []
#     for r in rows:
#         r_side = str(r.get("side", "")).lower()
#         if not r_side or r_side == side_mode or r_side in ["common", "shared", "both"]:
#             filtered.append(r)
#     return filtered

# # ---------- Home ----------
# if page == "🏠 Home":
#     st.markdown(f"""
#     <div class="hero">
#       <h1>💍 {name} ({selected_profile} View)</h1>
#       <div class="small">Your wedding command center, organized for both sides.</div>
#       <h2>{wd.strftime('%d %B %Y')} • ⏳ {days_left} days to go</h2>
#     </div>
#     """, unsafe_allow_html=True)

#     # 1. High-Level Metrics Overview
#     c1, c2, c3, c4 = st.columns(4)
#     tasks_list = list_rows("tasks", st.session_state.wedding_id, limit=200)
#     filtered_tasks = filter_by_side(tasks_list)
#     completed_tasks = sum(1 for t in filtered_tasks if t.get("status") == "Done")
#     total_tasks = len(filtered_tasks)
    
#     guests_list = list_rows("guests", st.session_state.wedding_id, limit=500)
#     filtered_guests = filter_by_side(guests_list)
#     confirmed_rsvp = sum(1 for g in filtered_guests if str(g.get("rsvp","")).lower() == "yes")
    
#     vendors_list = list_rows("vendors", st.session_state.wedding_id, limit=200)
#     filtered_vendors = filter_by_side(vendors_list)
    
#     funcs_list = list_rows("wedding_functions", st.session_state.wedding_id, limit=100)
#     filtered_funcs = filter_by_side(funcs_list)

#     c1.metric("📋 Task Progress", f"{completed_tasks} / {total_tasks}", delta=f"{int((completed_tasks/total_tasks)*100) if total_tasks > 0 else 0}% Done")
#     c2.metric("👥 Confirmed Guests", f"{confirmed_rsvp} / {len(filtered_guests)}")
#     c3.metric("📞 Booked Vendors", len(filtered_vendors))
#     c4.metric("💒 Total Functions", len(filtered_funcs))

#     st.markdown("---")

#     # 2. Split Layout: Actionable Items & Today's Schedule/Roadmap
#     col_left, col_right = st.columns([1.2, 1])

#     with col_left:
#         st.subheader("🚨 Priority Action Items")
#         if filtered_tasks:
#             # Filter out tasks that have no title to avoid empty cards
#             valid_pending_tasks = [t for t in filtered_tasks if t.get("status") != "Done" and t.get("title")]
            
#             if valid_pending_tasks:
#                 for t in valid_pending_tasks[:4]:
#                     with st.container(border=True):
#                         t_col1, t_col2 = st.columns([3, 1])
#                         t_col1.markdown(f"**📌 {t.get('title')}**")
#                         t_col1.caption(f"Due: {str(t.get('due_date','TBD'))[:10]} • Owner: {t.get('owner','N/A')}")
                        
#                         # Quick status toggle directly on home page
#                         if t_col2.button("✅ Done", key=f"home_done_{t.get('id')}"):
#                             if is_configured():
#                                 update_row("tasks", t["id"], {"status": "Done"})
#                                 st.rerun()
#             else:
#                 st.success("All tasks for this profile are completed! 🎉")
#         else:
#             st.info("No tasks logged yet. Head to Plan to add some.")

#     with col_right:
#         st.subheader("📍 Upcoming Functions Roadmap")
#         if filtered_funcs:
#             sorted_funcs = sorted([f for f in filtered_funcs if f.get("name") or f.get("function_event")], key=lambda x: str(x.get("event_date", "9999-12-31")))
#             if sorted_funcs:
#                 for f in sorted_funcs[:3]:
#                     with st.container(border=True):
#                         st.markdown(f"**🪔 {f.get('name', f.get('function_event'))}**")
#                         st.caption(f"📅 {str(f.get('event_date', f.get('planned_date', 'TBD')))[:10]} | 📍 {f.get('venue', f.get('location', 'TBD'))}")
#             else:
#                 st.info("No active functions found.")
#         else:
#             st.info("No wedding functions scheduled yet.")
            
#         st.markdown("### 💰 Budget Snapshot")
#         budgets_list = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=200))
#         if budgets_list:
#             df_b = pd.DataFrame(budgets_list)
#             tot_p = float(df_b["planned"].fillna(0).sum()) if "planned" in df_b.columns else 0.0
#             tot_a = float(df_b["actual"].fillna(0).sum()) if "actual" in df_b.columns else 0.0
#             st.progress(min(tot_a / tot_p if tot_p > 0 else 0.0, 1.0), text=f"Spent ₹{tot_a:,.0f} of ₹{tot_p:,.0f} Planned")
#         else:
#             st.caption("No budget tracking data added yet.")
# # ---------- Plan ----------
# elif page == "📅 Plan":
#     st.title(f"📅 Plan — {selected_profile} View")
#     tab1, tab2 = st.tabs(["Wedding Functions", "Master Checklist"])

#     with tab1:
#         st.markdown("""
#         <div style="padding: 1rem; border-radius: 14px; background: linear-gradient(135deg, #fff2e6, #ffe6d5); border: 1px solid #ffd1b3; margin-bottom: 1rem;">
#             <h3 style="color: #994d00; margin-top: 0;">🎉 Wedding Functions Master Command Center</h3>
#             <p style="margin-bottom: 0; color: #663300;">Customize your chronological timeline, shift sequence orders instantly, adjust budgets, schedule multiple family Kelvan dinners, and manage side allocations interactively.</p>
#         </div>
#         """, unsafe_allow_html=True)
        
#         funcs = filter_by_side(list_rows("wedding_functions", st.session_state.wedding_id, limit=100))
        
#         if funcs:
#             df_funcs = pd.DataFrame(funcs)
            
#             # Clean and properly convert sort_order to numeric
#             if "sort_order" not in df_funcs.columns or df_funcs["sort_order"].isna().all():
#                 df_funcs["sort_order"] = 0
#             else:
#                 df_funcs["sort_order"] = pd.to_numeric(df_funcs["sort_order"], errors="coerce").fillna(0).astype(int)

#             if "event_date" not in df_funcs.columns:
#                 df_funcs["event_date"] = None

#             # Sort the dataframe ascending by sort_order
#             df_funcs = df_funcs.sort_values(by="sort_order", ascending=True, na_position="last").reset_index(drop=True)

#             col1, col2, col3 = st.columns(3)
#             col1.metric("✨ Total Functions", len(df_funcs))
#             if "guests_est" in df_funcs.columns and df_funcs["guests_est"].notna().any():
#                 col2.metric("👥 Max Est. Guests", f"{df_funcs['guests_est'].max():,.0f}")
#             else:
#                 col2.metric("👥 Max Est. Guests", "0")
            
#             if "budget_inr" in df_funcs.columns:
#                 total_func_budget = df_funcs['budget_inr'].fillna(0).sum()
#                 col3.metric("💰 Total Functions Budget", f"₹{total_func_budget:,.0f}")
#             else:
#                 col3.metric("💰 Total Functions Budget", "₹0")
                
#             st.markdown("---")
            
#             view_mode = st.radio("Display Mode", ["📅 Interactive Timeline & Sequence", "👥 Side-by-Side Reassignment"], horizontal=True)
            
#             if view_mode == "📅 Interactive Timeline & Sequence":
#                 st.markdown("### 🗺️ Chronological Schedule & Sequence Control")
#                 st.caption("Change the 'Sequence' number (e.g., 1, 2, 3...) and click 'Save Updates' to instantly re-order your timeline.")
                
#                 for index, f in df_funcs.iterrows():
#                     func_name = str(f.get('name', f.get('function_event', 'Function')))
#                     is_kelvan = "kelvan" in func_name.lower()
                    
#                     with st.container(border=True):
#                         head_col1, head_col2, head_col3 = st.columns([3, 1, 1])
#                         with head_col1:
#                             current_seq = int(f.get('sort_order', 0) or 0)
#                             st.markdown(f"#### 🪔 {func_name} &nbsp; <span style='font-size:0.8rem; background:#ffe6d5; color:#994d00; padding:2px 8px; border-radius:10px;'>Seq: {current_seq}</span>", unsafe_allow_html=True)
#                         with head_col2:
#                             new_order = st.number_input("Sequence", value=current_seq, step=1, key=f"order_{f.get('id')}")
#                         with head_col3:
#                             curr_side = f.get('side', 'common')
#                             side_options = ["bride", "groom", "common"]
#                             side_index = side_options.index(curr_side) if curr_side in side_options else 2
#                             new_side = st.selectbox("Side", side_options, index=side_index, key=f"side_select_{f.get('id')}")

#                         mah_context = f.get('typical_maharashtrian_context', f.get('notes', 'Traditional Maharashtrian Ceremony'))
#                         notes_info = f.get('notes', '')
                        
#                         if is_kelvan:
#                             st.markdown(f"> **🍲 Kelvan Planner Summary:** Multi-family hosted dinners. **Active Schedule / Families:** {notes_info if notes_info else 'None scheduled yet'}")
#                         else:
#                             st.markdown(f"> **Cultural Context:** {mah_context}")

#                         if is_kelvan:
#                             # Kelvan only requires family list / scheduler matrix and basic controls (Sequence, Side, Save/Delete)
#                             st.markdown("##### 🍽️ Kelvan Family Scheduler Matrix")
#                             existing_notes_raw = str(f.get('notes', ''))
#                             parsed_entries = [e.strip() for e in existing_notes_raw.split(";") if e.strip()] if existing_notes_raw else []
                            
#                             kc1, kc2, kc3 = st.columns([1.5, 1, 1.5])
#                             family_input = kc1.text_input("Family Name", placeholder="e.g., Joshi Family", key=f"k_fam_{f.get('id')}")
#                             family_date = kc2.date_input("Hosting Date", value=wd, key=f"k_date_{f.get('id')}")
#                             family_loc = kc3.text_input("Hosting Location", placeholder="e.g., Baner Residence", key=f"k_loc_{f.get('id')}")
                            
#                             if st.button("➕ Add Family Schedule", key=f"add_k_fam_{f.get('id')}"):
#                                 if family_input:
#                                     loc_str = f" @ {family_loc}" if family_loc else ""
#                                     new_entry_str = f"{family_input} ({family_date.strftime('%d %b')}{loc_str})"
#                                     parsed_entries.append(new_entry_str)
#                                     updated_notes_str = "; ".join(parsed_entries)
                                    
#                                     if is_configured():
#                                         update_row("wedding_functions", f["id"], {"notes": updated_notes_str})
#                                         st.success(f"Added {family_input} to Kelvan schedule!")
#                                         st.rerun()
                            
#                             if parsed_entries:
#                                 st.caption("Current Scheduled Families:")
#                                 for idx_e, entry in enumerate(parsed_entries):
#                                     ec1, ec2 = st.columns([4, 1])
#                                     ec1.text(f"• {entry}")
#                                     if ec2.button("❌", key=f"del_entry_{f.get('id')}_{idx_e}"):
#                                         parsed_entries.pop(idx_e)
#                                         updated_notes_str = "; ".join(parsed_entries)
#                                         if is_configured():
#                                             update_row("wedding_functions", f["id"], {"notes": updated_notes_str})
#                                             st.rerun()
                                            
#                             new_notes = "; ".join(parsed_entries)
                            
#                             act_col1, act_col2, _ = st.columns([1, 1, 2])
#                             with act_col1:
#                                 if st.button("💾 Save Updates", key=f"save_func_{f.get('id')}"):
#                                     if is_configured():
#                                         update_payload = {
#                                             "side": new_side,
#                                             "sort_order": int(new_order),
#                                             "notes": new_notes
#                                         }
#                                         update_row("wedding_functions", f["id"], update_payload)
#                                         if f"order_{f.get('id')}" in st.session_state:
#                                             del st.session_state[f"order_{f.get('id')}"]
#                                         st.success("Kelvan schedule saved!")
#                                         st.rerun()
#                             with act_col2:
#                                 if st.button("🗑️ Delete Event", key=f"delete_func_{f.get('id')}"):
#                                     if is_configured():
#                                         delete_row("wedding_functions", f["id"])
#                                         st.warning("Function removed from roadmap.")
#                                         st.rerun()
#                         else:
#                             det_col1, det_col2 = st.columns(2)
#                             with det_col1:
#                                 curr_date = f.get('event_date', f.get('planned_date'))
#                                 try:
#                                     parsed_date = date.fromisoformat(str(curr_date)[:10]) if curr_date else wd
#                                 except ValueError:
#                                     parsed_date = wd
#                                 new_date = st.date_input("Event Date", value=parsed_date, key=f"date_{f.get('id')}")
#                                 new_venue = st.text_input("Venue / Location", value=str(f.get('venue', f.get('location', ''))), key=f"venue_{f.get('id')}")
#                             with det_col2:
#                                 new_notes = f.get('typical_maharashtrian_context', f.get('notes', ''))
#                                 new_guests = st.number_input("Estimated Guests", value=int(f.get('guests_est', 0) or 0), step=10, key=f"guests_{f.get('id')}")
#                                 new_budget = st.number_input("Allocated Budget (₹)", value=float(f.get('budget_inr', 0) or 0.0), step=5000.0, key=f"budget_{f.get('id')}")
                                
#                             act_col1, act_col2, _ = st.columns([1, 1, 2])
#                             with act_col1:
#                                 if st.button("💾 Save Updates", key=f"save_func_{f.get('id')}"):
#                                     if is_configured():
#                                         update_payload = {
#                                             "event_date": new_date.isoformat(),
#                                             "venue": new_venue,
#                                             "guests_est": new_guests,
#                                             "budget_inr": new_budget,
#                                             "side": new_side,
#                                             "sort_order": int(new_order)
#                                         }
#                                         update_row("wedding_functions", f["id"], update_payload)
#                                         if f"order_{f.get('id')}" in st.session_state:
#                                             del st.session_state[f"order_{f.get('id')}"]
#                                         st.success("Sequence and details saved!")
#                                         st.rerun()
#                             with act_col2:
#                                 if st.button("🗑️ Delete Event", key=f"delete_func_{f.get('id')}"):
#                                     if is_configured():
#                                         delete_row("wedding_functions", f["id"])
#                                         st.warning("Function removed from roadmap.")
#                                         st.rerun()
                            
#             elif view_mode == "👥 Side-by-Side Reassignment":
#                 st.markdown("### ⚖️ Bride vs. Groom Side Allocation Dashboard (Chronological Order)")
#                 st.caption("Ceremonies under each side are automatically sorted by your sequence order.")
#                 b_col, g_col = st.columns(2)
                
#                 all_raw_funcs = list_rows("wedding_functions", st.session_state.wedding_id, limit=100)
                
#                 df_all = pd.DataFrame(all_raw_funcs)
#                 if not df_all.empty:
#                     if "sort_order" not in df_all.columns:
#                         df_all["sort_order"] = 0
#                     else:
#                         df_all["sort_order"] = pd.to_numeric(df_all["sort_order"], errors="coerce").fillna(0).astype(int)
#                     df_all = df_all.sort_values(by="sort_order", ascending=True).to_dict(orient="records")
#                 else:
#                     df_all = []
                
#                 with b_col:
#                     st.markdown("#### 👰 Bride's Side Functions")
#                     bride_funcs = [f for f in df_all if str(f.get("side","")).lower() == "bride"]
#                     if bride_funcs:
#                         for bf in bride_funcs:
#                             with st.container(border=True):
#                                 seq_val = int(bf.get('sort_order', 0) or 0)
#                                 func_name = str(bf.get('name', bf.get('function_event', 'Function')))
#                                 is_kelvan_item = "kelvan" in func_name.lower()
                                
#                                 st.markdown(f"**💍 {func_name}** &nbsp; <span style='font-size:0.75rem; background:#ffe6d5; color:#994d00; padding:1px 6px; border-radius:8px;'>Seq: {seq_val}</span>", unsafe_allow_html=True)
                                
#                                 host_txt = ""
#                                 if is_kelvan_item and bf.get('notes'):
#                                     host_txt = f" | 🍽️ Hosting Schedule: {bf.get('notes')}"
#                                     st.caption(f"📍 Multiple Family Dinners{host_txt}")
#                                 else:
#                                     st.caption(f"📅 {str(bf.get('event_date','TBD'))[:10]} | 📍 {bf.get('venue','TBD')}")
                                
#                                 sub_c1, sub_c2 = st.columns(2)
#                                 with sub_c1:
#                                     if st.button("➡️ Groom Side", key=f"move_g_{bf.get('id')}"):
#                                         if is_configured():
#                                             update_row("wedding_functions", bf["id"], {"side": "groom"})
#                                             st.rerun()
#                                 with sub_c2:
#                                     if st.button("🗑️ Remove", key=f"del_b_{bf.get('id')}"):
#                                         if is_configured():
#                                             delete_row("wedding_functions", bf["id"])
#                                             st.rerun()
#                     else:
#                         st.info("No bride-specific functions assigned.")
                        
#                 with g_col:
#                     st.markdown("#### 👨 Groom's Side Functions")
#                     groom_funcs = [f for f in df_all if str(f.get("side","")).lower() == "groom"]
#                     if groom_funcs:
#                         for gf in groom_funcs:
#                             with st.container(border=True):
#                                 seq_val = int(gf.get('sort_order', 0) or 0)
#                                 func_name = str(gf.get('name', gf.get('function_event', 'Function')))
#                                 is_kelvan_item = "kelvan" in func_name.lower()
                                
#                                 st.markdown(f"**💍 {func_name}** &nbsp; <span style='font-size:0.75rem; background:#ffe6d5; color:#994d00; padding:1px 6px; border-radius:8px;'>Seq: {seq_val}</span>", unsafe_allow_html=True)
                                
#                                 host_txt = ""
#                                 if is_kelvan_item and gf.get('notes'):
#                                     host_txt = f" | 🍽️ Hosting Schedule: {gf.get('notes')}"
#                                     st.caption(f"📍 Multiple Family Dinners{host_txt}")
#                                 else:
#                                     st.caption(f"📅 {str(gf.get('event_date','TBD'))[:10]} | 📍 {gf.get('venue','TBD')}")
                                
#                                 sub_c3, sub_c4 = st.columns(2)
#                                 with sub_c3:
#                                     if st.button("⬅️ Bride Side", key=f"move_b_{gf.get('id')}"):
#                                         if is_configured():
#                                             update_row("wedding_functions", gf["id"], {"side": "bride"})
#                                             st.rerun()
#                                 with sub_c4:
#                                     if st.button("🗑️ Remove", key=f"del_g_{gf.get('id')}"):
#                                         if is_configured():
#                                             delete_row("wedding_functions", gf["id"])
#                                             st.rerun()
#                     else:
#                         st.info("No groom-specific functions assigned.")
#         else:
#             st.info("No wedding functions added yet. Use the form below to create your first event!")

#         st.markdown("---")
#         with st.expander("➕ Add New Wedding Function"):
#             with st.form("function_form"):
#                 a, b = st.columns(2)
#                 fname = a.text_input("Function Name", placeholder="e.g., Kelvan / Halad / Reception")
#                 fdate = b.date_input("Event Date", value=wd)
                
#                 c, d = st.columns(2)
#                 fvenue = c.text_input("Venue / Location Name")
#                 fnotes = d.text_input("Typical Maharashtrian Context", placeholder="e.g., Traditional pre-wedding family feast")
                
#                 if st.form_submit_button("✨ Add Ceremony to Roadmap"):
#                     if is_configured() and fname:
#                         current_side_val = st.session_state.get("selected_side", "bride")
#                         insert_row("wedding_functions", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": current_side_val if current_side_val != "both" else "common",
#                             "name": fname, 
#                             "event_date": fdate.isoformat(),
#                             "venue": fvenue,
#                             "notes": fnotes,
#                             "sort_order": 0
#                         })
#                         st.success("Function added successfully!")
#                         st.rerun()

#     with tab2:
#         st.subheader("Master Checklist")
        
#         # Enforce strict side mapping based on the active profile view header
#         current_side_val = st.session_state.get("selected_side", "bride")
#         locked_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
        
#         # Display clear info banner indicating which side/profile view is currently active for new tasks
#         side_display_name = locked_side.capitalize() if locked_side != "common" else "Both / Shared"
#         st.info(f"📌 **Active Checklist Context:** New tasks added below will automatically be assigned to the **{side_display_name}** side.")

#         # Completely lock the owner value based on active view side (fixed/disabled selection)
#         if locked_side == "groom":
#             fixed_owner = "Groom"
#         elif locked_side == "bride":
#             fixed_owner = "Bride"
#         else:
#             fixed_owner = "Couple"

#         with st.form("task_form"):
#             title = st.text_input("Task Description")
#             x, y, z = st.columns(3)
#             due = x.date_input("Due Date", value=date.today())
#             priority = y.selectbox("Priority Level", ["Low", "Medium", "High", "Urgent"])
            
#             # Use text_input disabled=True so user cannot change the locked owner tag
#             owner = z.text_input("Owner Tag", value=fixed_owner, disabled=True)
            
#             category_options = [
#                 "Invitations & Stationery", 
#                 "Venue & Catering", 
#                 "Decor & Florals", 
#                 "Attire & Jewelry", 
#                 "Photography & Videography", 
#                 "Rituals & Pandit Ji", 
#                 "Makeup & Grooming", 
#                 "Entertainment & Music", 
#                 "Gifts & Favors", 
#                 "Logistics & Transport", 
#                 "General / Other"
#             ]
#             category = st.selectbox("Category / Domain", category_options)

#             if st.form_submit_button("➕ Add Task Item"):
#                 if is_configured() and title:
#                     insert_row("tasks", {
#                         "wedding_id": st.session_state.wedding_id, 
#                         "side": locked_side,
#                         "title": title,
#                         "due_date": due.isoformat(), 
#                         "priority": priority,
#                         "owner": fixed_owner, 
#                         "category": category, 
#                         "status": "Not Started"
#                     })
#                     st.success("Task added successfully.")
#                     st.rerun()

#         tasks = filter_by_side(list_rows("tasks", st.session_state.wedding_id, limit=200))
#         if tasks:
#             for t in tasks:
#                 if t.get("title"):
#                     with st.container(border=True):
#                         c1, c2, c3, c4 = st.columns([3, 2, 1.5, 0.8])
#                         c1.markdown(f"**📌 {t.get('title')}**")
#                         c1.caption(f"Domain: {t.get('category','General')} • Owner: {t.get('owner','Unassigned')} • Side: {t.get('side','common').capitalize()}")
#                         c2.write(f"Due: {str(t.get('due_date','TBD'))[:10]}")
                        
#                         current_status = t.get("status") if t.get("status") in ["Not Started", "In Progress", "Done"] else "Not Started"
#                         status_options = ["Not Started", "In Progress", "Done"]
#                         new_status = c3.selectbox("Status", status_options, index=status_options.index(current_status), key=f"status_{t.get('id')}")
#                         if new_status != t.get("status") and is_configured():
#                             update_row("tasks", t["id"], {"status": new_status})
#                             st.rerun()
                            
#                         with c4:
#                             st.write("") # vertical spacing alignment
#                             if st.button("🗑️", key=f"del_task_{t.get('id')}", help="Delete Task"):
#                                 if is_configured():
#                                     delete_row("tasks", t["id"])
#                                     st.warning("Task deleted.")
#                                     st.rerun()
#         else:
#             st.info("No checklist tasks found for this profile view.")
# # ---------- People ----------
# elif page == "👥 People":
#     st.title(f"👥 People, Guest List & Room Manager — {selected_profile} View")
    
#     tab1, tab2, tab3, tab4 = st.tabs([
#         "📊 Tabular Guest Directory", 
#         "🏨 Room Allocations & CRUD", 
#         "➕ Add Single Guest", 
#         "📥 Bulk Import Guests"
#     ])
    
#     # 1. Fetch raw data reliably from Supabase
#     raw_guests = list_rows("guests", st.session_state.wedding_id, limit=1000)

#     if raw_guests:
#         df_guests = pd.DataFrame(raw_guests)
#     else:
#         df_guests = pd.DataFrame()

#     # 2. Resilient Schema Mapping & Fallback so columns always exist in memory even if missing in DB
#     required_columns = {
#         "id": None,
#         "name": "Unnamed Guest",
#         "side": "common",
#         "group_category": "General",
#         "guests_count": 1,
#         "rsvp_status": "Pending",
#         "table_allocation": "Unassigned",
#         "phone": ""
#     }

#     for col, default_val in required_columns.items():
#         if col not in df_guests.columns:
#             df_guests[col] = default_val

#     # Ensure correct data types
#     df_guests["guests_count"] = pd.to_numeric(df_guests["guests_count"], errors="coerce").fillna(1).astype(int)
#     df_guests["name"] = df_guests["name"].astype(str)

#     # Filter by profile side if applicable
#     if "side" in df_guests.columns and selected_profile.lower() in ["bride", "groom"]:
#         viewable_guests = df_guests[
#             (df_guests["side"].astype(str).str.lower() == selected_profile.lower()) | 
#             (df_guests["side"].astype(str).str.lower() == "common") |
#             (df_guests["side"].astype(str).str.lower() == "nan")
#         ]
#     else:
#         viewable_guests = df_guests

#     # Helper function for safe payload insertion (strictly filters to columns that exist in the DB schema)
#     def safe_guest_payload(raw_data):
#         payload = {
#             "wedding_id": raw_data.get("wedding_id"),
#             "name": raw_data.get("name")
#         }
#         optional_keys = ["side", "phone", "table_allocation", "guests_count", "rsvp_status", "group_category"]
#         for k in optional_keys:
#             if k in raw_data and raw_data[k] is not None and str(raw_data[k]).lower() != "nan":
#                 if k in df_guests.columns:
#                     payload[k] = raw_data[k]
#         return payload

#     # Hindi Translation mapping dictionary for keys/values
#     hi_translations = {
#         "Comprehensive Tabular Guest Directory": "व्यापक अतिथि सूची निर्देशिका",
#         "Review, filter, and manage your complete guest roster.": "अपनी पूरी अतिथि सूची की समीक्षा करें, फ़िल्टर करें और प्रबंधित करें।",
#         "Search Guest Name": "अतिथि का नाम खोजें",
#         "Filter Side": "पक्ष फ़िल्टर करें",
#         "Filter Group": "समूह फ़िल्टर करें",
#         "Filter RSVP": "आरएसवीपी फ़िल्टर करें",
#         "Total Displayed Records": "कुल प्रदर्शित रिकॉर्ड",
#         "Total Headcount": "कुल अतिथियों की संख्या",
#         "Confirmed RSVPs": "पुष्टि किए गए आरएसवीपी",
#         "Dedicated Room Allocations & Stay Manager": "समर्पित कमरा आवंटन और प्रवास प्रबंधक",
#         "Manage hotel rooms, assign lodging blocks, and organize guest stays.": "होटल के कमरे प्रबंधित करें, ठहरने के ब्लॉक आवंटित करें और अतिथि प्रवास व्यवस्थित करें।",
#         "Guests Lodged": "ठहरे हुए अतिथि",
#         "Awaiting Room Assignment": "कमरा आवंटन की प्रतीक्षा है",
#         "Unique Rooms / Blocks": "अद्वितीय कमरे / ब्लॉक",
#         "Add Single Guest": "एकल अतिथि जोड़ें",
#         "Guest Name / Family Head *": "अतिथि का नाम / परिवार प्रमुख *",
#         "Side": "पक्ष",
#         "Group / Category": "समूह / श्रेणी",
#         "Total Headcount in Party": "पार्टी में कुल संख्या",
#         "RSVP Status": "आरएसवीपी स्थिति",
#         "Phone Number": "फ़ोन नंबर",
#         "Table Seating Allocation": "टेबल बैठने का आवंटन",
#         "Save Guest to Database": "डेटाबेस में अतिथि सहेजें",
#         "Bulk Import Guest List via Excel / CSV": "एक्सेल / सीएसवी के माध्यम से थोक आयात अतिथि सूची",
#         "Confirm & Import All Guests": "पुष्टि करें और सभी अतिथियों को आयात करें"
#     }

#     def t(text):
#         if st.session_state.get("lang_mode", "English") == "Hindi (हिंदी)":
#             return hi_translations.get(text, text)
#         return text


#     # --- TAB 1: Tabular Guest Directory ---
#     with tab1:
#         lang_col1, lang_col2 = st.columns([4, 1])
#         with lang_col1:
#             st.markdown(f"### 📊 {t('Comprehensive Tabular Guest Directory')}")
#             st.caption(t("Review, filter, and manage your complete guest roster."))
#         with lang_col2:
#             lang_mode = st.selectbox("🌐 Language", ["English", "Hindi (हिंदी)"], key="lang_mode_selector")
        
#         if not df_guests.empty:
#             fc1, fc2, fc3, fc4 = st.columns(4)
#             with fc1:
#                 search_query = st.text_input(f"🔍 {t('Search Guest Name')}", placeholder="Type name...", key="dir_search_v3")
#             with fc2:
#                 side_filter = st.selectbox(f"📁 {t('Filter Side')}", ["All", "Bride", "Groom", "Common"], key="dir_side_v3")
#             with fc3:
#                 available_groups = ["All"] + list(df_guests["group_category"].dropna().unique())
#                 group_filter = st.selectbox(f"🏷️ {t('Filter Group')}", available_groups, key="dir_group_v3")
#             with fc4:
#                 rsvp_filter = st.selectbox(f"📋 {t('Filter RSVP')}", ["All", "Pending", "Confirmed", "Declined"], key="dir_rsvp_v3")
            
#             grid_df = viewable_guests.copy()
#             if search_query:
#                 grid_df = grid_df[grid_df["name"].str.contains(search_query, case=False, na=False)]
#             if side_filter != "All":
#                 grid_df = grid_df[grid_df["side"].astype(str).str.lower() == side_filter.lower()]
#             if group_filter != "All":
#                 grid_df = grid_df[grid_df["group_category"] == group_filter]
#             if rsvp_filter != "All":
#                 grid_df = grid_df[grid_df["rsvp_status"].astype(str).str.lower() == rsvp_filter.lower()]
            
#             mc1, mc2, mc3 = st.columns(3)
#             mc1.metric(f"👥 {t('Total Displayed Records')}", len(grid_df))
#             mc2.metric(f"🎟️ {t('Total Headcount')}", int(grid_df["guests_count"].sum()) if not grid_df.empty else 0)
#             mc3.metric(f"✅ {t('Confirmed RSVPs')}", len(grid_df[grid_df["rsvp_status"].astype(str).str.lower() == "confirmed"]))
            
#             st.markdown("---")
            
#             display_cols = ["name", "side", "group_category", "guests_count", "rsvp_status", "table_allocation", "phone"]
#             valid_display_cols = [c for c in display_cols if c in grid_df.columns]
            
#             # Enhanced Table view with increased font styling via custom HTML/CSS wrapper
#             st.markdown("""
#                 <style>
#                 table {
#                     font-size: 16px !important;
#                 }
#                 th {
#                     font-size: 17px !important;
#                     font-weight: bold !important;
#                 }
#                 td {
#                     font-size: 16px !important;
#                 }
#                 </style>
#             """, unsafe_allow_html=True)

#             # Interactive multi-selection deletion workflow
#             st.markdown("#### 🗑️ Select Guests for Bulk Deletion")
#             if not grid_df.empty:
#                 grid_df_selectable = grid_df.copy()
#                 grid_df_selectable.insert(0, "Select", False)
                
#                 edited_df = st.data_editor(
#                     grid_df_selectable[ ["Select"] + valid_display_cols ],
#                     use_container_width=True,
#                     hide_index=True,
#                     key="guest_multi_delete_editor"
#                 )
                
#                 selected_rows_to_delete = edited_df[edited_df["Select"] == True]
                
#                 dc1, dc2 = st.columns([3, 1])
#                 with dc1:
#                     st.write(f"Selected **{len(selected_rows_to_delete)}** guest(s) for removal.")
#                 with dc2:
#                     if st.button("🗑️ Delete Selected Guests", type="primary", key="execute_multi_delete_btn"):
#                         if len(selected_rows_to_delete) > 0 and is_configured():
#                             deleted_count = 0
#                             for _, sel_row in selected_rows_to_delete.iterrows():
#                                 guest_nm = sel_row["name"]
#                                 target_match = grid_df[grid_df["name"] == guest_nm]
#                                 if not target_match.empty:
#                                     target_row = target_match.iloc[0]
#                                     if "id" in target_row and pd.notna(target_row["id"]):
#                                         delete_row("guests", target_row["id"])
#                                         if "session_rooms" in st.session_state and guest_nm in st.session_state.session_rooms:
#                                             del st.session_state.session_rooms[guest_nm]
#                                         deleted_count += 1
#                             st.success(f"Successfully deleted {deleted_count} guest(s)!")
#                             st.rerun()
#                         else:
#                             st.warning("Please select at least one guest checkbox to delete.")
#         else:
#             st.warning("⚠️ No guest records found in the database. Please add a guest using the 'Add Single Guest' or 'Bulk Import' tab.")

#     # --- TAB 2: Room Allocations & CRUD ---
#     with tab2:
#         st.markdown(f"### 🏨 {t('Dedicated Room Allocations & Stay Manager')}")
#         st.caption(t("Manage hotel rooms, assign lodging blocks, and organize guest stays."))
        
#         if "session_rooms" not in st.session_state:
#             st.session_state.session_rooms = {}
#         if "hotel_floorplan" not in st.session_state:
#             st.session_state.hotel_floorplan = None

#         df_guests["room_allocation"] = df_guests["name"].map(lambda x: st.session_state.session_rooms.get(x, "Unassigned"))

#         assigned_room_df = df_guests[~df_guests["room_allocation"].astype(str).str.lower().isin(["unassigned", "", "nan", "none"])]
#         unassigned_room_df = df_guests[df_guests["room_allocation"].astype(str).str.lower().isin(["unassigned", "", "nan", "none"])]
        
#         rc1, rc2, rc3 = st.columns(3)
#         rc1.metric(f"🏨 {t('Guests Lodged')}", len(assigned_room_df))
#         rc2.metric(f"🧳 {t('Awaiting Room Assignment')}", len(unassigned_room_df))
#         rc3.metric(f"🚪 {t('Unique Rooms / Blocks')}", len(assigned_room_df["room_allocation"].dropna().unique()))
        
#         st.markdown("---")
#         st.markdown("#### 🛠️ Room Allocation & Floor Plan Control Panel")
        
#         crud_action = st.radio("Choose Room Operation", ["assign_room", "bulk_reassign_room", "clear_room", "floorplan_manager"], horizontal=True, format_func=lambda x: {
#             "assign_room": "➕ Assign / Search Guest Room",
#             "bulk_reassign_room": "📦 Move Entire Block",
#             "clear_room": "🧹 Unassign Room",
#             "floorplan_manager": "🗺️ Floor Plan & Visual Tiles"
#         }[x])
        
#         if crud_action == "assign_room":
#             with st.form("single_room_crud_form"):
#                 sc1, sc2, sc3 = st.columns(3)
#                 guest_search_query = sc1.text_input("🔍 Filter / Search Guest or Family", placeholder="Type name to filter...")
                
#                 filtered_guest_list = list(df_guests["name"].dropna().unique())
#                 if guest_search_query:
#                     filtered_guest_list = [g for g in filtered_guest_list if guest_search_query.lower() in g.lower()]
                
#                 target_guest_name = sc1.selectbox("Select Filtered Guest / Family", filtered_guest_list if filtered_guest_list else ["No matches found"])
#                 current_room = st.session_state.session_rooms.get(target_guest_name, "Unassigned")
#                 new_room_no = sc2.text_input("Room Number / Hotel Block", value=str(current_room) if str(current_room).lower() not in ["unassigned", "nan"] else "")
#                 sc3.write("")
#                 sc3.write("")
#                 submit_room_update = st.form_submit_button("💾 Save Room Assignment")
                
#                 if submit_room_update and target_guest_name != "No matches found" and target_guest_name:
#                     st.session_state.session_rooms[target_guest_name] = new_room_no if new_room_no else "Unassigned"
#                     st.success(f"Assigned room '{new_room_no}' to {target_guest_name}!")
#                     st.rerun()
                            
#         elif crud_action == "bulk_reassign_room":
#             with st.form("bulk_room_crud_form"):
#                 bc1, bc2, bc3 = st.columns(3)
#                 existing_rooms = [r for r in df_guests["room_allocation"].dropna().unique() if str(r).lower() not in ["unassigned", "nan", ""]]
#                 source_room = bc1.selectbox("Select Existing Room to Move", existing_rooms if existing_rooms else ["None available"])
#                 destination_room = bc2.text_input("New Room Number / Block")
#                 bc3.write("")
#                 bc3.write("")
#                 submit_bulk_room = st.form_submit_button("🔄 Move Room Occupants")
                
#                 if submit_bulk_room and source_room != "None available" and destination_room:
#                     count_moved = 0
#                     for gname, rval in st.session_state.session_rooms.items():
#                         if str(rval) == str(source_room):
#                             st.session_state.session_rooms[gname] = destination_room
#                             count_moved += 1
#                     st.success(f"Successfully moved {count_moved} occupants from Room {source_room} to Room {destination_room}!")
#                     st.rerun()
                        
#         elif crud_action == "clear_room":
#             with st.form("clear_room_form"):
#                 cc1, cc2 = st.columns([3, 1])
#                 guest_to_clear = cc1.selectbox("Select Guest to Remove from Room", list(df_guests["name"].dropna().unique()))
#                 cc2.write("")
#                 cc2.write("")
#                 submit_clear = st.form_submit_button("🧹 Clear Room Assignment")
                
#                 if submit_clear and guest_to_clear:
#                     st.session_state.session_rooms[guest_to_clear] = "Unassigned"
#                     st.success(f"Cleared room for {guest_to_clear}!")
#                     st.rerun()

#         elif crud_action == "floorplan_manager":
#             st.markdown("#### 🗺️ Hotel Floor Plan Layout & Visual Block Tiles")
#             uploaded_floorplan = st.file_uploader("Upload Hotel Floor Plan Image (.png, .jpg, .jpeg)", type=["png", "jpg", "jpeg"], key="hotel_floorplan_uploader")
#             if uploaded_floorplan is not None:
#                 st.session_state.hotel_floorplan = uploaded_floorplan
#                 st.success("Floor plan uploaded successfully!")
            
#             if st.session_state.get("hotel_floorplan") is not None:
#                 st.image(st.session_state.hotel_floorplan, caption="Uploaded Hotel Floor Plan", use_container_width=True)
            
#             st.markdown("---")
#             st.markdown("#### 🪟 Allocated Family Name Tiles")
#             all_rooms = sorted(df_guests["room_allocation"].fillna("Unassigned").unique(), key=str)
            
#             # Display responsive card/tile grid layout
#             tile_cols = st.columns(3)
#             for idx, rm in enumerate(all_rooms):
#                 room_title = str(rm) if rm and str(rm).lower() not in ["nan", "none", ""] else "Unassigned / No Room"
#                 occupants = df_guests[df_guests["room_allocation"].fillna("Unassigned") == rm]
                
#                 with tile_cols[idx % 3]:
#                     st.markdown(f"""
#                         <div style="padding: 15px; border-radius: 10px; border: 2px solid #ff4b4b; background-color: #fafafa; margin-bottom: 15px;">
#                             <h4 style="margin: 0; color: #ff4b4b;">🚪 Room / Block: {room_title}</h4>
#                             <p style="margin: 5px 0; font-size: 14px; font-weight: bold; color: #333;">Total Heads: {int(occupants['guests_count'].sum())}</p>
#                             <hr style="margin: 5px 0;">
#                             <p style="margin: 0; font-size: 15px;"><b>Families / Guests:</b><br>{'<br>'.join([f"• {n}" for n in occupants['name'].tolist()])}</p>
#                         </div>
#                     """, unsafe_allow_html=True)

#         st.markdown("---")
#         st.markdown("#### 🚪 Room Occupancy Lists")
#         all_rooms_list = sorted(df_guests["room_allocation"].fillna("Unassigned").unique(), key=str)
#         for rm in all_rooms_list:
#             room_title = str(rm) if rm and str(rm).lower() not in ["nan", "none", ""] else "Unassigned / No Room"
#             occupants = df_guests[df_guests["room_allocation"].fillna("Unassigned") == rm]
            
#             with st.expander(f"Block / Room: {room_title} ({len(occupants)} Party / {occupants['guests_count'].sum()} Heads)"):
#                 st.dataframe(
#                     occupants[["name", "side", "group_category", "guests_count", "phone", "table_allocation"]],
#                     use_container_width=True,
#                     hide_index=True
#                 )

#     # --- TAB 3: Add Single Guest ---
#     with tab3:
#         st.markdown(f"### ➕ {t('Add Single Guest')}")
#         current_side_val = st.session_state.get("selected_side", "bride")
#         default_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
        
#         with st.form("single_guest_form_final", clear_on_submit=True):
#             g_col1, g_col2 = st.columns(2)
#             name = g_col1.text_input(t("Guest Name / Family Head *"))
#             side = g_col2.selectbox(t("Side"), ["bride", "groom", "common"], index=["bride", "groom", "common"].index(default_side) if default_side in ["bride", "groom", "common"] else 2)
            
#             g_col3, g_col4 = st.columns(2)
#             group_category = g_col3.text_input(t("Group / Category"), value="Family", placeholder="e.g., Family, Friends, Relatives")
#             guests_count = g_col4.number_input(t("Total Headcount in Party"), value=1, min_value=1, step=1)
            
#             g_col5, g_col6 = st.columns(2)
#             rsvp_status = g_col5.selectbox(t("RSVP Status"), ["Pending", "Confirmed", "Declined"])
#             phone = g_col6.text_input(t("Phone Number"), placeholder="+919876543210")
            
#             g_col7, _ = st.columns(2)
#             table_allocation = g_col7.text_input(t("Table Seating Allocation"), placeholder="e.g., Table 1, VIP Table")
            
#             submitted = st.form_submit_button(t("Save Guest to Database"))
#             if submitted:
#                 if is_configured() and name:
#                     cleaned_name = name.strip()
#                     existing_names = [str(n).strip().lower() for n in df_guests["name"].dropna().unique()] if not df_guests.empty else []
                    
#                     if cleaned_name.lower() in existing_names:
#                         st.error(f"❌ A guest with the name '{cleaned_name}' already exists in your guest list! Please use a unique name or family identifier.")
#                     else:
#                         raw_payload = {
#                             "wedding_id": st.session_state.wedding_id,
#                             "name": cleaned_name,
#                             "side": side,
#                             "group_category": group_category,
#                             "guests_count": int(guests_count),
#                             "rsvp_status": rsvp_status,
#                             "table_allocation": table_allocation,
#                             "phone": phone
#                         }
                        
#                         try:
#                             insert_row("guests", safe_guest_payload(raw_payload))
#                             st.success(f"Successfully saved {cleaned_name} to Supabase!")
#                             st.rerun()
#                         except Exception as err:
#                             try:
#                                 basic_payload = {
#                                     "wedding_id": st.session_state.wedding_id,
#                                     "name": cleaned_name,
#                                     "side": side,
#                                     "phone": phone
#                                 }
#                                 insert_row("guests", basic_payload)
#                                 st.success(f"Successfully saved {cleaned_name} (basic fields) to Supabase!")
#                                 st.rerun()
#                             except Exception as inner_err:
#                                 st.error(f"Database error inserting guest: {inner_err}")
#                 elif not name:
#                     st.error("Please enter a guest name.")

#     # --- TAB 4: Bulk Import Guests ---
#     with tab4:
#         st.markdown(f"### 📊 {t('Bulk Import Guest List via Excel / CSV')}")
#         st.markdown("""
#         Upload your spreadsheet to instantly import your entire guest list. 
#         Make sure your file includes columns like `name`, `side`, `group_category`, `guests_count`, `rsvp_status`, `table_allocation`, and `phone`.
#         """)
        
#         sample_data = pd.DataFrame([
#             {
#                 "name": "Mr. & Mrs. Kulkarni",
#                 "side": selected_profile.lower() if selected_profile.lower() in ["bride", "groom"] else "common",
#                 "group_category": "Family",
#                 "guests_count": 2,
#                 "rsvp_status": "Pending",
#                 "table_allocation": "Table 1",
#                 "phone": "+919876543210"
#             }
#         ])
        
#         csv_template = sample_data.to_csv(index=False).encode('utf-8')
#         st.download_button(
#             label="📥 Download Sample CSV Template",
#             data=csv_template,
#             file_name="wedding_guest_list_template.csv",
#             mime="text/csv"
#         )
        
#         st.markdown("---")
#         uploaded_file = st.file_uploader("Upload Excel (.xlsx) or CSV File", type=["csv", "xlsx"], key="bulk_guest_uploader_v3")
        
#         if uploaded_file is not None:
#             try:
#                 if uploaded_file.name.endswith('.csv'):
#                     df_upload = pd.read_csv(uploaded_file)
#                 else:
#                     df_upload = pd.read_excel(uploaded_file)
                
#                 st.success(f"Successfully loaded file with {len(df_upload)} rows!")
#                 st.dataframe(df_upload.head(), use_container_width=True)
                
#                 if st.button(t("Confirm & Import All Guests"), key="confirm_bulk_import_btn_v3"):
#                     if is_configured():
#                         imported_count = 0
#                         skipped_count = 0
#                         existing_names = [str(n).strip().lower() for n in df_guests["name"].dropna().unique()] if not df_guests.empty else []
                        
#                         for _, row in df_upload.iterrows():
#                             guest_name = str(row.get("name", "")).strip()
#                             if guest_name and guest_name.lower() != "nan":
#                                 if guest_name.lower() in existing_names:
#                                     skipped_count += 1
#                                     continue # Skip duplicates automatically
                                    
#                                 row_side = str(row.get("side", selected_profile.lower())).strip().lower()
#                                 if row_side not in ["bride", "groom", "common"]:
#                                     row_side = "common"
                                    
#                                 # Build exact raw dict matching the Supabase column requirements directly
#                                 direct_payload = {
#                                     "wedding_id": st.session_state.wedding_id,
#                                     "name": guest_name,
#                                     "side": row_side,
#                                     "group_category": str(row.get("group_category", "General")),
#                                     "guests_count": int(row.get("guests_count", 1) or 1) if pd.notna(row.get("guests_count")) else 1,
#                                     "rsvp_status": str(row.get("rsvp_status", "Pending")),
#                                     "table_allocation": str(row.get("table_allocation", "")),
#                                     "phone": str(row.get("phone", ""))
#                                 }
                                
#                                 try:
#                                     # Directly insert the payload into the Supabase table via standard API call
#                                     insert_row("guests", direct_payload)
#                                     existing_names.append(guest_name.lower())
#                                     imported_count += 1
#                                 except Exception as bulk_err:
#                                     try:
#                                         # Minimal fallback payload if extra columns fail strict table checks
#                                         basic_row = {
#                                             "wedding_id": st.session_state.wedding_id,
#                                             "name": guest_name,
#                                             "side": row_side,
#                                             "phone": str(row.get("phone", ""))
#                                         }
#                                         insert_row("guests", basic_row)
#                                         existing_names.append(guest_name.lower())
#                                         imported_count += 1
#                                     except Exception as inner_fallback_err:
#                                         st.error(f"Failed to insert row '{guest_name}': {inner_fallback_err}")
                                    
#                         st.success(f"Successfully inserted {imported_count} new guests into your database! (Skipped {skipped_count} duplicate names)")
#                         st.rerun()
#             except Exception as e:
#                 st.error(f"Error processing import file: {e}")
# # ---------- Money ----------
# elif page == "💰 Money":
#     st.title(f"💰 Money & Vendor Payouts — {selected_profile} View")
    
#     money_tab1, money_tab2 = st.tabs(["📊 Budget Ledger", "💳 Payments & Dues & History"])
    
#     # Custom CSS to increase table font size across the money section
#     st.markdown("""
#         <style>
#         /* Increase dataframe table font size */
#         div[data-testid="stDataFrame"] div.dvn-scroller {
#             font-size: 16px !important;
#         }
#         </style>
#     """, unsafe_allow_html=True)
    
#     # Budget Ledger Tab implementation strictly filtering out null, empty, or zero-value records
#     with money_tab1:
#         st.markdown("### 📊 Budget Ledger & Financial Overview")
#         st.caption("Track planned allocations versus actual commitments with strict budget guardrails and real-time financial health indicators.")

#         # 1. Fetch existing budgets from database for the current active wedding and side filter
#         budget_rows = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=500))

#         preset_budget_categories = [
#             "Venue", "Catering", "Decor", "Photography & Videography", 
#             "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
#             "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
#         ]

#         col_left, col_right = st.columns([1, 1.3])

#         with col_left:
#             st.markdown("#### ✍️ Add / Update Category Budget")
#             with st.form("budget_ledger_form"):
#                 b_category = st.selectbox("📂 Select Category", preset_budget_categories, key="ledger_cat_sel")
                
#                 b_planned = st.number_input("Planned Budget (₹)", min_value=0.0, step=5000.0, value=50000.0, key="ledger_planned_input")
#                 st.caption(f"💬 In Words: **{number_to_indian_words(b_planned)}**")
                
#                 b_actual = st.number_input("Actual / Committed Amount (₹)", min_value=0.0, step=1000.0, value=0.0, key="ledger_actual_input")
#                 st.caption(f"💬 In Words: **{number_to_indian_words(b_actual)}**")
                
#                 b_notes = st.text_input("Notes / Remarks", placeholder="e.g., Estimated with advance paid")

#                 submit_budget_btn = st.form_submit_button("💾 Save Budget Record")

#                 if submit_budget_btn:
#                     # STRICT MATHEMATICAL VALIDATION: BLOCK OVER-BUDGETING ENTRIES IMMEDIATELY
#                     if b_actual > b_planned:
#                         st.error(f"❌ Error: Actual or committed amount (₹{b_actual:,.0f}) cannot exceed the Planned Budget (₹{b_planned:,.0f}). Please adjust your figures.")
#                     elif is_configured():
#                         current_side_val = st.session_state.get("selected_side", "bride")
#                         existing_entry_id = None
#                         if budget_rows:
#                             for row in budget_rows:
#                                 if str(row.get("category", "")).strip().lower() == b_category.strip().lower():
#                                     existing_entry_id = row.get("id")
#                                     break
                        
#                         budget_payload = {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": current_side_val if current_side_val != "both" else "common",
#                             "category": b_category,
#                             "planned": b_planned,
#                             "actual": b_actual,
#                             "notes": b_notes
#                         }

#                         if existing_entry_id:
#                             update_row("budgets", existing_entry_id, budget_payload)
#                             st.success(f"Updated budget for **{b_category}** successfully.")
#                         else:
#                             insert_row("budgets", budget_payload)
#                             st.success(f"Added budget for **{b_category}** successfully.")
#                         st.rerun()

#             st.markdown("---")
#             st.markdown("#### ⚙️ Manage Category")
            
#             # Prepare clean validated rows for management and display
#             active_saved_categories = []
#             df_grouped = pd.DataFrame()
            
#             if budget_rows:
#                 df_b_raw = pd.DataFrame(budget_rows)
#                 if not df_b_raw.empty and "category" in df_b_raw.columns:
#                     df_b_raw["category_clean"] = df_b_raw["category"].astype(str).str.strip()
#                     df_b_raw["planned_num"] = pd.to_numeric(df_b_raw["planned"], errors="coerce").fillna(0.0)
#                     df_b_raw["actual_num"] = pd.to_numeric(df_b_raw["actual"], errors="coerce").fillna(0.0)
                    
#                     # STRICT PRUNING: Drop any empty, NaN, or completely zeroed category rows
#                     df_b_valid = df_b_raw[
#                         (df_b_raw["category_clean"] != "") & 
#                         (df_b_raw["category_clean"].str.lower() != "nan") & 
#                         ((df_b_raw["planned_num"] > 0) | (df_b_raw["actual_num"] > 0))
#                     ]
                    
#                     if not df_b_valid.empty:
#                         df_grouped = df_b_valid.groupby("category_clean", as_index=False).agg({
#                             "planned_num": "sum",
#                             "actual_num": "sum"
#                         })
#                         active_saved_categories = df_grouped["category_clean"].tolist()

#             if active_saved_categories:
#                 m_sub_col1, m_sub_col2 = st.columns([1.3, 1])
                
#                 with m_sub_col1:
#                     cat_to_modify = st.selectbox("Select Category", active_saved_categories, key="mod_cat_selector", label_visibility="collapsed")
                
#                 with m_sub_col2:
#                     if st.button("🗑️ Delete", type="secondary", use_container_width=True):
#                         if is_configured():
#                             client = get_client()
#                             try:
#                                 client.table("budgets").delete().eq("wedding_id", st.session_state.wedding_id).ilike("category", cat_to_modify).execute()
#                                 st.success(f"Deleted budget for **{cat_to_modify}**.")
#                                 st.rerun()
#                             except Exception as e:
#                                 st.error(f"Error deleting record: {e}")
                
#                 st.caption("💡 To update values, submit a new valid record for the category using the form above.")
#             else:
#                 st.info("No active budget categories available for management.")

#             st.markdown("---")
#             st.markdown("#### 🥧 Actual Spending Share by Category")
            
#             if not df_grouped.empty:
#                 df_pie = df_grouped[df_grouped["actual_num"] > 0]
#                 if not df_pie.empty:
#                     import plotly.express as px
#                     fig_pie = px.pie(
#                         df_pie, 
#                         names="category_clean", 
#                         values="actual_num", 
#                         hole=0.4
#                     )
#                     fig_pie.update_traces(textposition='inside', textinfo='percent+label')
#                     fig_pie.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=260)
#                     st.plotly_chart(fig_pie, use_container_width=True)
#                 else:
#                     st.info("💡 Add actual or committed expenses to active categories to view the spending share chart.")
#             else:
#                 st.info("No budget entries created yet.")

#         with col_right:
#             st.markdown("#### 📋 Budget Breakdown Table (Active Categories)")

#             if not df_grouped.empty:
#                 df_grouped["remaining_num"] = df_grouped["planned_num"] - df_grouped["actual_num"]

#                 display_df = pd.DataFrame({
#                     "Category": df_grouped["category_clean"],
#                     "Planned (₹)": df_grouped["planned_num"],
#                     "Actual (₹)": df_grouped["actual_num"],
#                     "Remaining (₹)": df_grouped["remaining_num"]
#                 })

#                 # Clean fixed-height scrollable dataframe showing exact added items with zero empty padding rows
#                 st.dataframe(display_df, use_container_width=True, hide_index=True, height=min(250, 75 + (len(display_df) * 35)))

#                 tot_planned = df_grouped["planned_num"].sum()
#                 tot_actual = df_grouped["actual_num"].sum()
#                 tot_remaining = tot_planned - tot_actual

#                 m_col1, m_col2, m_col3 = st.columns(3)
#                 m_col1.metric("Total Planned", f"₹{tot_planned:,.0f}")
#                 m_col2.metric("Total Actual", f"₹{tot_actual:,.0f}")
#                 m_col3.metric("Net Buffer", f"₹{tot_remaining:,.0f}", delta=f"{(tot_actual/tot_planned)*100:.1f}% Utilized" if tot_planned > 0 else "0% Utilized", delta_color="inverse")
#             else:
#                 st.info("No active budget categories found. Add categories using the form on the left.")

#     with money_tab2:
#         st.markdown("### 💳 Category-Wise Payments, Advances & Installments")
#         st.caption("Select a category, choose your vendor, and log disbursements with strict contract and balance checks.")
        
#         # 1. Fetch saved vendors, budget ledger, and payments from database
#         saved_vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
#         budget_rows = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=500))
#         all_payments = filter_by_side(list_rows("payments", st.session_state.wedding_id, limit=500))
        
#         preset_pay_categories = [
#             "Venue", "Catering", "Decor", "Photography & Videography", 
#             "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
#             "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
#         ]
        
#         # Category Selector
#         selected_pay_cat = st.selectbox("📂 Select Expense Category", preset_pay_categories, key="pay_cat_selector")

#         # Filter saved vendors matching this category (case-insensitive check)
#         category_vendors = []
#         if saved_vendors:
#             category_vendors = [
#                 v.get("name") for v in saved_vendors 
#                 if v.get("name") and str(v.get("category", "")).strip().lower() == selected_pay_cat.strip().lower()
#             ]
            
#         col_form, col_summary = st.columns([1.2, 1])
        
#         with col_form:
#             st.markdown(f"#### Log Transaction for: **{selected_pay_cat}**")
            
#             if category_vendors:
#                 chosen_vendor = st.selectbox("Select Booked Vendor", category_vendors, key=f"vendor_sel_{selected_pay_cat}")
                
#                 # Calculate existing total contract and already paid amounts for this specific vendor
#                 existing_vendor_contract = 0.0
#                 already_paid_sum = 0.0
#                 if all_payments:
#                     df_check = pd.DataFrame(all_payments)
#                     if "payee" in df_check.columns:
#                         v_matched = df_check[df_check["payee"].astype(str).str.strip().str.lower() == chosen_vendor.strip().lower()]
#                         if not v_matched.empty:
#                             if "total_contract" in v_matched.columns:
#                                 existing_vendor_contract = float(v_matched["total_contract"].fillna(0).max())
#                             if "amount" in v_matched.columns:
#                                 already_paid_sum = float(v_matched["amount"].fillna(0).sum())
                
#                 remaining_contract_balance = max(0.0, existing_vendor_contract - already_paid_sum)
                
#                 # Check if the contract is already fully settled (Remaining Balance is 0)
#                 is_fully_settled = (existing_vendor_contract > 0 and remaining_contract_balance <= 0)
                
#                 if is_fully_settled:
#                     st.success(f"🎉 **Contract Fully Settled!**\n\nVendor **{chosen_vendor}** has reached a remaining balance of **₹0**. No further payments can be logged for this contract.")
#                 else:
#                     with st.form(f"payment_form_{selected_pay_cat}"):
#                         # Single unified payment amount input field to completely prevent state/type confusion
#                         status = st.selectbox(
#                             "Payment Type", 
#                             ["Advance Payment", "Partial Payment", "Full Amount Payment"], 
#                             key=f"status_type_{selected_pay_cat}"
#                         )
                        
#                         p_col1, p_col2 = st.columns(2)
                        
#                         # Contract Amount logic with Number-to-Words
#                         if existing_vendor_contract > 0:
#                             total_contract_amount = existing_vendor_contract
#                             p_col1.info(f"📋 Saved Contract: **₹{total_contract_amount:,.0f}**\n\n💡 Already Paid: **₹{already_paid_sum:,.0f}**\n\n📌 **Remaining: ₹{remaining_contract_balance:,.0f}**")
#                         else:
#                             total_contract_amount = p_col1.number_input("Total Vendor Contract Amount (₹)", min_value=0.0, step=1000.0, value=10000.0, key=f"tot_amt_{selected_pay_cat}")
#                             p_col1.caption(f"💬 In Words: **{number_to_indian_words(total_contract_amount)}**")
                        
#                         # Disbursement input with Number-to-Words
#                         default_input_val = remaining_contract_balance if (existing_vendor_contract > 0 and status == "Full Amount Payment") else 1000.0
#                         disbursement_amount = p_col2.number_input("Disbursement Amount (₹)", min_value=0.0, step=100.0, value=default_input_val, key=f"disburse_amt_{selected_pay_cat}")
#                         p_col2.caption(f"💬 In Words: **{number_to_indian_words(disbursement_amount)}**")
                        
#                         p_col3, p_col4 = st.columns(2)
#                         payment_date = p_col3.date_input("Payment Date", value=date.today())
#                         notes_trail = p_col4.text_input("Transaction Notes", placeholder="e.g., UPI transfer / Milestone installment")
                        
#                         submit_payment_btn = st.form_submit_button("➕ Log Transaction Record")
                        
#                         if submit_payment_btn:
#                             if is_configured() and chosen_vendor:
#                                 current_ref_contract = existing_vendor_contract if existing_vendor_contract > 0 else total_contract_amount
#                                 current_ref_remaining = max(0.0, current_ref_contract - already_paid_sum)
                                
#                                 # STRICT MATHEMATICAL VALIDATION: STOP USER IMMEDIATELY ON ANY OVERFLOW WITH NO AUTO-CORRECTION
#                                 if disbursement_amount > current_ref_contract:
#                                     st.error(f"❌ Error: Payment amount (₹{disbursement_amount:,.0f}) exceeds the Total Contract Amount of ₹{current_ref_contract:,.0f}.")
#                                 elif existing_vendor_contract > 0 and disbursement_amount > current_ref_remaining:
#                                     st.error(f"❌ Error: Payment amount (₹{disbursement_amount:,.0f}) exceeds your current remaining balance of ₹{current_ref_remaining:,.0f}. You cannot pay more than what is left on the contract.")
#                                 else:
#                                     # Automatically tag status as "Full Amount Payment" if the payment clears the remaining balance to 0 exactly
#                                     final_status = status
#                                     if (current_ref_remaining - disbursement_amount) <= 0:
#                                         final_status = "Full Amount Payment"
                                        
#                                     current_side_val = st.session_state.get("selected_side", "bride")
#                                     insert_row("payments", {
#                                         "wedding_id": st.session_state.wedding_id,
#                                         "side": current_side_val if current_side_val != "both" else "common",
#                                         "payee": chosen_vendor, 
#                                         "category": selected_pay_cat,
#                                         "amount": disbursement_amount, 
#                                         "total_contract": total_contract_amount,
#                                         "payment_date": payment_date.isoformat(), 
#                                         "status": final_status,
#                                         "notes": notes_trail
#                                     })
#                                     st.success("Transaction logged successfully.")
#                                     st.rerun()
#             else:
#                 st.warning(f"⚠️ No vendors found under **{selected_pay_cat}**.")
#                 st.info("💡 **Action Required:** Please go to the **📞 Vendors** page from the sidebar menu, add a vendor under this exact category first, and then return here to log payments.")

#         with col_summary:
#             st.markdown("#### 📊 Financial Audit & Balance")
            
#             # Robust case-insensitive planned budget lookup
#             planned_cat_budget = 0.0
#             if budget_rows:
#                 for b in budget_rows:
#                     b_cat = str(b.get("category", "")).strip().lower()
#                     if b_cat == selected_pay_cat.strip().lower():
#                         planned_cat_budget += float(b.get("planned", 0) or 0)
            
#             # Simple, accurate math breakdown for this category
#             total_cat_paid = 0.0
#             total_advance_paid = 0.0
#             total_partial_paid = 0.0
#             total_contract_sum = 0.0
#             cat_payments_df = pd.DataFrame()
            
#             if all_payments:
#                 df_p = pd.DataFrame(all_payments)
#                 if "category" in df_p.columns:
#                     df_p["clean_cat"] = df_p["category"].astype(str).str.strip().str.lower()
#                     cat_payments_df = df_p[df_p["clean_cat"] == selected_pay_cat.strip().lower()]
                    
#                     if not cat_payments_df.empty:
#                         total_cat_paid = float(cat_payments_df["amount"].fillna(0).sum())
                        
#                         if "total_contract" in df_p.columns:
#                             total_contract_sum = float(cat_payments_df["total_contract"].fillna(0).max())
                        
#                         if "status" in df_p.columns:
#                             adv_df = cat_payments_df[cat_payments_df["status"].astype(str).str.contains("Advance", case=False, na=False)]
#                             total_advance_paid = float(adv_df["amount"].fillna(0).sum()) if not adv_df.empty else 0.0
                            
#                             part_df = cat_payments_df[cat_payments_df["status"].astype(str).str.contains("Partial", case=False, na=False)]
#                             total_partial_paid = float(part_df["amount"].fillna(0).sum()) if not part_df.empty else 0.0
                            
#                             # If subsequent payments cleared the balance and were tagged as Full Payment, allocate cleanly to partials
#                             if not adv_df.empty and len(cat_payments_df) > 1 and total_partial_paid == 0.0:
#                                 total_partial_paid = total_cat_paid - total_advance_paid
            
#             remaining_cat_due = max(0.0, total_contract_sum - total_cat_paid)
            
#             # Render category metrics breakdown
#             st.metric(f"Planned Budget ({selected_pay_cat})", f"₹{planned_cat_budget:,.0f}")
#             st.metric(f"Total Contract Value", f"₹{total_contract_sum:,.0f}")
#             st.metric(f"Total Advances Paid", f"₹{total_advance_paid:,.0f}")
#             st.metric(f"Total Partials Paid", f"₹{total_partial_paid:,.0f}")
#             st.metric(f"Total Disbursed So Far", f"₹{total_cat_paid:,.0f}")
#             st.metric(f"Remaining Balance Due", f"₹{remaining_cat_due:,.0f}", delta=f"₹{planned_cat_budget - total_cat_paid:,.0f} vs Budget" if planned_cat_budget > 0 else "No Budget Set", delta_color="normal")

#         st.markdown("---")
#         st.markdown(f"#### 📜 Transaction History Trail — {selected_pay_cat}")
        
#         if not cat_payments_df.empty:
#             display_cols = [c for c in ["payee", "amount", "total_contract", "payment_date", "status", "notes"] if c in cat_payments_df.columns]
#             st.dataframe(cat_payments_df[display_cols], use_container_width=True, hide_index=True)
            
#             st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
#             if st.button(f"🗑️ Clear All Transactions for {selected_pay_cat}", type="secondary"):
#                 if is_configured():
#                     client = get_client()
#                     try:
#                         client.table("payments").delete().eq("wedding_id", st.session_state.wedding_id).ilike("category", selected_pay_cat).execute()
#                         st.success(f"Cleared all transaction records for {selected_pay_cat}.")
#                         st.rerun()
#                     except Exception as e:
#                         st.error(f"Error clearing records: {e}")
#         else:
#             st.info(f"No transaction records logged yet for category: **{selected_pay_cat}**.")
# # ---------- Vendors ----------
# elif page == "📞 Vendors":
#     st.title(f"📞 Vendors Directory & Contact Sharing — {selected_profile} View")
    
#     vendor_tab1, vendor_tab2 = st.tabs(["📋 Vendors Directory & Management", "📱 Share Vendor Contact & vCard QR"])
    
#     preset_vendor_categories = [
#         "Venue", "Catering", "Decor", "Photography & Videography", 
#         "Makeup & Hair", "Attire & Jewellery", "Entertainment & DJ", 
#         "Invitations & Gifts", "Rituals & Priest", "Transportation", "Miscellaneous"
#     ]
    
#     with vendor_tab1:
#         st.markdown("#### ➕ Add New Vendor Contract")
        
#         with st.form("vendor_form"):
#             a, b, c = st.columns(3)
#             vname = a.text_input("Vendor Name")
#             vcat = b.selectbox("Category", preset_vendor_categories)
            
#             # Country Code Dropdown & Phone Input Side-by-Side
#             phone_col1, phone_col2 = c.columns([1.2, 2.2])
#             country_code = phone_col1.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], key="add_vendor_cc")
#             raw_vphone = phone_col2.text_input("Phone Number", placeholder="9876543210")
            
#             d, e = st.columns(2)
#             contact = d.text_input("Contact Person Name")
#             notes = e.text_input("Contract Notes / Terms")
            
#             if st.form_submit_button("➕ Save Vendor Contract"):
#                 full_phone = f"{country_code} {raw_vphone.strip()}" if raw_vphone.strip() else ""
                
#                 if not vname.strip():
#                     st.error("⚠️ Vendor Name cannot be empty.")
#                 elif raw_vphone.strip() and not validate_phone_number(raw_vphone):
#                     st.error("⚠️ Please enter a valid phone number (at least 10 digits).")
#                 elif is_configured():
#                     existing_vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
#                     name_exists = any(str(v.get("name", "")).strip().lower() == vname.strip().lower() for v in existing_vendors) if existing_vendors else False
                    
#                     if name_exists:
#                         st.error(f"⚠️ A vendor named '{vname}' already exists in your directory. Please use a unique name.")
#                     else:
#                         current_side_val = st.session_state.get("selected_side", "bride")
#                         insert_row("vendors", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": current_side_val if current_side_val != "both" else "common",
#                             "name": vname.strip(), "category": vcat, "phone": full_phone, "contact_person": contact, "notes": notes
#                         })
#                         st.success("Vendor added successfully.")
#                         st.rerun()
                    
#         vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
#         if vendors:
#             st.markdown("---")
#             st.markdown("#### 📋 Booked Vendors Directory & Management")
#             st.caption("Review your saved vendors, update their information, or delete records directly.")
            
#             # Display each vendor in a structured row with Edit and Delete options
#             for idx, v in enumerate(vendors):
#                 v_id = v.get("id")
#                 v_name = v.get("name", "Unnamed Vendor")
#                 v_cat = v.get("category", "General")
#                 v_phone = v.get("phone", "N/A")
#                 v_contact = v.get("contact_person", "N/A")
#                 v_notes = v.get("notes", "N/A")
                
#                 cols = st.columns([2, 1.5, 1.5, 1.5, 2, 0.9, 0.9])
#                 cols[0].markdown(f"**{v_name}**")
#                 cols[1].markdown(f"📂 `{v_cat}`")
#                 cols[2].markdown(f"📞 {v_phone}")
#                 cols[3].markdown(f"👤 {v_contact}")
#                 cols[4].markdown(f"📝 {v_notes}")
                
#                 # Edit Button Trigger
#                 edit_key = f"edit_toggle_{v_id}_{idx}"
#                 is_editing = cols[5].button("✏️ Edit", key=edit_key)
                
#                 # Delete Button Trigger
#                 with cols[6]:
#                     if st.button("🗑️ Delete", key=f"del_vendor_{v_id}_{idx}", type="secondary"):
#                         if is_configured() and v_id:
#                             client = get_client()
#                             try:
#                                 client.table("vendors").delete().eq("id", v_id).execute()
#                                 st.success(f"Deleted '{v_name}' successfully.")
#                                 st.rerun()
#                             except Exception as e:
#                                 st.error(f"Error deleting vendor: {e}")
                
#                 # Inline Update Form displayed if Edit is clicked
#                 if st.session_state.get(f"state_editing_{v_id}", False) or is_editing:
#                     st.session_state[f"state_editing_{v_id}"] = True
                    
#                     with st.form(f"update_vendor_form_{v_id}"):
#                         st.markdown(f"##### Editing Details for: **{v_name}**")
#                         u1, u2, u3 = st.columns(3)
#                         up_name = u1.text_input("Vendor Name", value=v_name)
                        
#                         old_cat = v_cat
#                         cat_index = preset_vendor_categories.index(old_cat) if old_cat in preset_vendor_categories else 0
#                         up_cat = u2.selectbox("Category", preset_vendor_categories, index=cat_index, key=f"up_cat_{v_id}")
                        
#                         # Parse existing phone into country code and local number if possible for the edit form
#                         existing_phone_parts = v_phone.split(" ", 1) if v_phone and v_phone != "N/A" else ["+91", ""]
#                         default_cc = existing_phone_parts[0] if existing_phone_parts[0] in ["+91", "+1", "+44", "+971", "+61"] else "+91"
#                         default_num = existing_phone_parts[1] if len(existing_phone_parts) > 1 else (v_phone if v_phone != "N/A" else "")
                        
#                         up_cc_col, up_ph_col = u3.columns([1.2, 2.2])
#                         up_cc = up_cc_col.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], index=["+91", "+1", "+44", "+971", "+61"].index(default_cc) if default_cc in ["+91", "+1", "+44", "+971", "+61"] else 0, key=f"up_cc_{v_id}")
#                         up_phone_num = up_ph_col.text_input("Phone Number", value=default_num, key=f"up_ph_{v_id}")
                        
#                         u4, u5 = st.columns(2)
#                         up_contact = u4.text_input("Contact Person Name", value=v_contact if v_contact != "N/A" else "")
#                         up_notes = u5.text_input("Contract Notes / Terms", value=v_notes if v_notes != "N/A" else "")
                        
#                         sub_col1, sub_col2 = st.columns(2)
#                         if sub_col1.form_submit_button("💾 Save Updates"):
#                             final_up_phone = f"{up_cc} {up_phone_num.strip()}" if up_phone_num.strip() else ""
#                             if up_phone_num.strip() and not validate_phone_number(up_phone_num):
#                                 st.error("⚠️ Please enter a valid phone number (at least 10 digits).")
#                             elif is_configured() and v_id:
#                                 client = get_client()
#                                 try:
#                                     client.table("vendors").update({
#                                         "name": up_name.strip(),
#                                         "category": up_cat,
#                                         "phone": final_up_phone,
#                                         "contact_person": up_contact,
#                                         "notes": up_notes
#                                     }).eq("id", v_id).execute()
#                                     st.session_state[f"state_editing_{v_id}"] = False
#                                     st.success("Vendor details updated successfully.")
#                                     st.rerun()
#                                 except Exception as e:
#                                     st.error(f"Error updating vendor: {e}")
                                    
#                         if sub_col2.form_submit_button("❌ Cancel"):
#                             st.session_state[f"state_editing_{v_id}"] = False
#                             st.rerun()

#                 st.markdown("<hr style='margin: 5px 0px; opacity: 0.2;'>", unsafe_allow_html=True)
#         else:
#             st.info("No vendor profiles logged for this profile view yet.")

#     with vendor_tab2:
#         st.markdown("### 📱 Share Vendor Contact, QR & vCard File")
#         st.caption("Select a category to view and choose from available vendors, then generate a scan-to-save QR code or downloadable `.vcf` file.")
        
#         vendors = filter_by_side(list_rows("vendors", st.session_state.wedding_id, limit=500))
        
#         if vendors:
#             df_v = pd.DataFrame(vendors)
            
#             fc1, fc2 = st.columns(2)
            
#             categories = ["All"] + list(df_v["category"].dropna().unique()) if "category" in df_v.columns else ["All"]
#             selected_cat_filter = fc1.selectbox("Filter by Category", categories, key="vcard_cat_filter")
            
#             filtered_v_df = df_v.copy()
#             if selected_cat_filter != "All":
#                 filtered_v_df = filtered_v_df[filtered_v_df["category"] == selected_cat_filter]
                
#             vendor_names = list(filtered_v_df["name"].dropna().unique()) if not filtered_v_df.empty else []
#             selected_vendor_name = fc2.selectbox("Select Vendor from Category", vendor_names if vendor_names else ["No vendors found"], key="vcard_vendor_select")
            
#             matched_row = filtered_v_df[filtered_v_df["name"] == selected_vendor_name]
            
#             if not matched_row.empty and selected_vendor_name != "No vendors found":
#                 v_data = matched_row.iloc[0]
#                 def_name = str(v_data.get("name", "Vendor"))
#                 raw_full_phone = str(v_data.get("phone", ""))
#                 def_cat = str(v_data.get("category", "Vendor Service"))
#                 def_notes = str(v_data.get("notes", ""))
#                 def_contact = str(v_data.get("contact_person", ""))
                
#                 # Split country code and local number for vcard generation preview
#                 split_p = raw_full_phone.split(" ", 1) if raw_full_phone else ["+91", ""]
#                 vcard_cc = split_p[0] if split_p[0] in ["+91", "+1", "+44", "+971", "+61"] else "+91"
#                 vcard_num = split_p[1] if len(split_p) > 1 else raw_full_phone
                
#                 org_text = f"{def_cat} (Contact: {def_contact})" if def_contact else def_cat
#             else:
#                 def_name, vcard_cc, vcard_num, org_text, def_notes = "", "+91", "", "", ""

#             c_col1, c_col2 = st.columns(2)
#             with c_col1:
#                 with st.form("vcard_generator_form"):
#                     st.markdown("#### Confirm / Edit Contact Details")
#                     full_name = st.text_input("Vendor / Contact Name", value=def_name)
                    
#                     v_cc_col, v_ph_col = st.columns([1.2, 2.2])
#                     gen_cc = v_cc_col.selectbox("Code", ["+91", "+1", "+44", "+971", "+61"], index=["+91", "+1", "+44", "+971", "+61"].index(vcard_cc) if vcard_cc in ["+91", "+1", "+44", "+971", "+61"] else 0, key="gen_vcard_cc")
#                     phone_num_digits = v_ph_col.text_input("Phone Number", value=vcard_num)
                    
#                     email_address = st.text_input("Email Address", placeholder="vendor@example.com")
#                     org_name = st.text_input("Category / Organization", value=org_text)
                    
#                     generate_vcard_btn = st.form_submit_button("📇 Refresh & Generate QR Options")

#             with c_col2:
#                 final_phone_combined = f"{gen_cc} {phone_num_digits.strip()}" if phone_num_digits.strip() else ""
                
#                 if phone_num_digits.strip():
#                     if not validate_phone_number(phone_num_digits):
#                         st.error("⚠️ Invalid phone number format.")
#                     else:
#                         vcard_data = f"""BEGIN:VCARD
# VERSION:3.0
# FN:{full_name}
# TEL;TYPE=CELL:{final_phone_combined}
# EMAIL:{email_address}
# ORG:{org_name}
# END:VCARD"""
                        
#                         import urllib.parse
#                         import requests
                        
#                         encoded_data = urllib.parse.quote(vcard_data)
#                         qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={encoded_data}"
                        
#                         st.image(qr_url, caption=f"Scan to save contact: {full_name}", width=200)
                        
#                         try:
#                             response = requests.get(qr_url)
#                             if response.status_code == 200:
#                                 st.download_button(
#                                     label="📥 Download QR Code Image",
#                                     data=response.content,
#                                     file_name=f"QR_{full_name.replace(' ', '_')}.png",
#                                     mime="image/png"
#                                 )
#                         except Exception:
#                             st.info("Direct image download unavailable. You can right-click the QR image above to save it.")

#                         st.download_button(
#                             label="📤 Download .vcf Contact File",
#                             data=vcard_data,
#                             file_name=f"{full_name.replace(' ', '_')}.vcf",
#                             mime="text/vcard"
#                         )
#                 else:
#                     st.info("Please provide a valid phone number to generate options.")
#         else:
#             st.info("No vendor profiles found in the database. Please add vendors in the 'Vendors Directory' tab first.")

# # ---------- Personal Prep ----------
# elif page == "💍 Personal Prep":
#     st.title("💍 Personal Preparation & Trackers")
    
#     current_side_val = st.session_state.get("selected_side", "both")
    
#     # Conditionally build tabs based on selected side filter
#     if current_side_val == "bride":
#         tab_list = ["👰 Bride", "💎 Jewellery", "💆 Grooming"]
#     elif current_side_val == "groom":
#         tab_list = ["👨 Groom", "💎 Jewellery", "💆 Grooming"]
#     else:
#         tab_list = ["👨 Groom", "👰 Bride", "💎 Jewellery", "💆 Grooming"]
        
#     tabs = st.tabs(tab_list)
    
#     # Map tabs correctly based on active list
#     if current_side_val == "bride":
#         tab_groom = None
#         tab_bride = tabs[0]
#         tab_jewellery = tabs[1]
#         tab_grooming = tabs[2]
#     elif current_side_val == "groom":
#         tab_groom = tabs[0]
#         tab_bride = None
#         tab_jewellery = tabs[1]
#         tab_grooming = tabs[2]
#     else:
#         tab_groom = tabs[0]
#         tab_bride = tabs[1]
#         tab_jewellery = tabs[2]
#         tab_grooming = tabs[3]
        
#     if tab_groom:
#         with tab_groom:
#             st.markdown("### 👨 Groom Side Todo List & Remarks")
#             groom_tasks = [t for t in list_rows("tasks", st.session_state.wedding_id, limit=200) if str(t.get("side","")).lower() == "groom" and t.get("title")]
            
#             groom_suggestions = [
#                 "Finalize Sherwani / Suit fitting",
#                 "Select Safa and Kilangi",
#                 "Book Sehra / Groom Accessories",
#                 "Coordinate Joota Chupai arrangements",
#                 "Finalize Groom Entry songs / Dhol booking",
#                 "Complete Bachelor Party planning",
#                 "Buy Wedding Band / Rings"
#             ]
            
#             selected_g_suggestion = st.selectbox("💡 Quick Suggestion Template", ["-- Select from suggestions or type below --"] + groom_suggestions, key="g_sugg")
#             default_g_title = selected_g_suggestion if selected_g_suggestion != "-- Select from suggestions or type below --" else ""

#             with st.form("quick_groom_task"):
#                 q_cols = st.columns([2.5, 1.5, 1])
#                 new_gt_title = q_cols[0].text_input("Groom Todo Task", value=default_g_title, placeholder="e.g., Finalize Sherwani fitting")
#                 new_gt_date = q_cols[1].date_input("Due Date", value=date.today())
#                 if q_cols[2].form_submit_button("➕ Add Todo"):
#                     if is_configured() and new_gt_title:
#                         insert_row("tasks", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": "groom",
#                             "title": new_gt_title,
#                             "due_date": new_gt_date.isoformat(),
#                             "priority": "Medium",
#                             "owner": "Groom",
#                             "category": "General",
#                             "status": "Not Started"
#                         })
#                         st.success("Todo added!")
#                         st.rerun()
                        
#             st.markdown("---")
#             if groom_tasks:
#                 groom_table_data = []
#                 for gt in groom_tasks:
#                     is_done = str(gt.get('status', '')).lower() == "done"
#                     groom_table_data.append({
#                         "Done": is_done,
#                         "Task": gt.get('title', ''),
#                         "Due Date": str(gt.get('due_date', 'TBD'))[:10],
#                         "Remarks": gt.get('category', 'General'),
#                         "Delete": False,
#                         "ID": gt.get('id')
#                     })
                
#                 edited_groom_df = st.data_editor(
#                     pd.DataFrame(groom_table_data)[["Done", "Task", "Due Date", "Remarks", "Delete"]],
#                     use_container_width=True,
#                     hide_index=True,
#                     key="groom_todos_editor"
#                 )
                
#                 if st.button("💾 Save Table Changes", key="save_groom_table"):
#                     if is_configured():
#                         for idx, row in edited_groom_df.iterrows():
#                             task_id = groom_table_data[idx]["ID"]
#                             if row["Delete"]:
#                                 delete_row("tasks", task_id)
#                             else:
#                                 new_status_val = "Done" if row["Done"] else "Not Started"
#                                 update_row("tasks", task_id, {
#                                     "title": row["Task"],
#                                     "due_date": row["Due Date"],
#                                     "category": row["Remarks"],
#                                     "status": new_status_val
#                                 })
#                         st.success("Groom todos updated successfully!")
#                         st.rerun()
#             else:
#                 st.info("No groom todos found yet.")
            
#     if tab_bride:
#         with tab_bride:
#             st.markdown("### 👰 Bride Side Todo List & Remarks")
#             bride_tasks = [t for t in list_rows("tasks", st.session_state.wedding_id, limit=200) if str(t.get("side","")).lower() == "bride" and t.get("title")]
            
#             bride_suggestions = [
#                 "Bridal Lehenga final fitting & alterations",
#                 "Bridal Jewellery matching & final pickup",
#                 "Mehendi design & artist final confirmation",
#                 "Makeup artist trial session (Bridal)",
#                 "Chooda and Kalire shopping / selection",
#                 "Bridal footwear comfort check & break-in",
#                 "Emergency bridal kit preparation"
#             ]
            
#             selected_b_suggestion = st.selectbox("💡 Quick Suggestion Template", ["-- Select from suggestions or type below --"] + bride_suggestions, key="b_sugg")
#             default_b_title = selected_b_suggestion if selected_b_suggestion != "-- Select from suggestions or type below --" else ""

#             with st.form("quick_bride_task"):
#                 bq_cols = st.columns([2.5, 1.5, 1])
#                 new_bt_title = bq_cols[0].text_input("Bride Todo Task", value=default_b_title, placeholder="e.g., Bridal lehenga blouse trial")
#                 new_bt_date = bq_cols[1].date_input("Due Date", value=date.today(), key="b_due")
#                 if bq_cols[2].form_submit_button("➕ Add Todo"):
#                     if is_configured() and new_bt_title:
#                         insert_row("tasks", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": "bride",
#                             "title": new_bt_title,
#                             "due_date": new_bt_date.isoformat(),
#                             "priority": "Medium",
#                             "owner": "Bride",
#                             "category": "General",
#                             "status": "Not Started"
#                         })
#                         st.success("Todo added!")
#                         st.rerun()
                        
#             st.markdown("---")
#             if bride_tasks:
#                 bride_table_data = []
#                 for bt in bride_tasks:
#                     is_b_done = str(bt.get('status', '')).lower() == "done"
#                     bride_table_data.append({
#                         "Done": is_b_done,
#                         "Task": bt.get('title', ''),
#                         "Due Date": str(bt.get('due_date', 'TBD'))[:10],
#                         "Remarks": bt.get('category', 'General'),
#                         "Delete": False,
#                         "ID": bt.get('id')
#                     })
                
#                 edited_bride_df = st.data_editor(
#                     pd.DataFrame(bride_table_data)[["Done", "Task", "Due Date", "Remarks", "Delete"]],
#                     use_container_width=True,
#                     hide_index=True,
#                     key="bride_todos_editor"
#                 )
                
#                 if st.button("💾 Save Table Changes", key="save_bride_table"):
#                     if is_configured():
#                         for idx, row in edited_bride_df.iterrows():
#                             task_id = bride_table_data[idx]["ID"]
#                             if row["Delete"]:
#                                 delete_row("tasks", task_id)
#                             else:
#                                 new_b_status_val = "Done" if row["Done"] else "Not Started"
#                                 update_row("tasks", task_id, {
#                                     "title": row["Task"],
#                                     "due_date": row["Due Date"],
#                                     "category": row["Remarks"],
#                                     "status": new_b_status_val
#                                 })
#                         st.success("Bride todos updated successfully!")
#                         st.rerun()
#             else:
#                 st.info("No bride todos found yet.")
            
#     with tab_jewellery:
#         st.markdown("### 💎 Heirloom & Jewellery Inventory Tracker")
        
#         jewellery_suggestions = [
#             "Traditional Gold Mangalsutra",
#             "Antique Polki Necklace Set",
#             "Diamond Engagement Ring",
#             "Gold Bangles / Kangan",
#             "Jhumkas / Ear Rings",
#             "Maang Tikka / Matha Patti",
#             "Groom Gold Chain / Bracelet",
#             "Nath (Bridal Nose Ring)",
#             "Chooda and Kalire",
#             "Thushi / Maharashtrian Necklace",
#             "Mohanmal / Kolhapuri Saaj",
#             "Bangles & Patli",
#             "Groom Pearl Mala (Moti Mala)",
#             "Sarpech / Kalangi for Safa",
#             "Bajubandh / Armlet",
#             "Payal / Anklets",
#             "Toe Rings / Bichhiya"
#         ]
        
#         selected_jewel_suggestion = st.selectbox("💡 Quick Jewellery Suggestion", ["-- Select from suggestions or type below --"] + jewellery_suggestions, key="jewel_sugg")
#         default_jewel_item = selected_jewel_suggestion if selected_jewel_suggestion != "-- Select from suggestions or type below --" else ""

#         with st.form("jewellery_form"):
#             item = st.text_input("Jewellery Item Name", value=default_jewel_item, placeholder="e.g., Traditional Gold Mangalsutra")
#             qty_cols = st.columns(2)
#             qty = qty_cols[0].number_input("Quantity", min_value=1, step=1, value=1)
#             notes = qty_cols[1].text_input("Locker / Custodian Notes", placeholder="e.g., Bank Locker #42")
            
#             if st.form_submit_button("➕ Add Jewellery Item"):
#                 if is_configured() and item:
#                     target_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
#                     insert_row("jewellery", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": target_side,
#                         "item": item,
#                         "quantity": qty,
#                         "notes": notes
#                     })
#                     st.success("Jewellery added successfully!")
#                     st.rerun()
                    
#         st.markdown("---")
#         jewellery = filter_by_side(list_rows("jewellery", st.session_state.wedding_id, limit=500))
#         if jewellery:
#             jewellery_table_data = []
#             for j in jewellery:
#                 jewellery_table_data.append({
#                     "Item": j.get('item', ''),
#                     "Qty": j.get('quantity', 1),
#                     "Remarks / Locker": j.get('notes', ''),
#                     "Delete": False,
#                     "ID": j.get('id')
#                 })
            
#             edited_jewellery_df = st.data_editor(
#                 pd.DataFrame(jewellery_table_data)[["Item", "Qty", "Remarks / Locker", "Delete"]],
#                 use_container_width=True,
#                 hide_index=True,
#                 key="jewellery_table_editor"
#             )
            
#             if st.button("💾 Save Jewellery Changes", key="save_jewellery_table"):
#                 if is_configured():
#                     for idx, row in edited_jewellery_df.iterrows():
#                         jewel_id = jewellery_table_data[idx]["ID"]
#                         if row["Delete"]:
#                             delete_row("jewellery", jewel_id)
#                         else:
#                             update_row("jewellery", jewel_id, {
#                                 "item": row["Item"],
#                                 "quantity": int(row["Qty"]),
#                                 "notes": row["Remarks / Locker"]
#                             })
#                     st.success("Jewellery inventory updated successfully!")
#                     st.rerun()
#         else:
#             st.info("No jewellery items logged yet.")
            
#     with tab_grooming:
#         st.markdown("### 💆 Grooming, Skincare & Salon Trials Schedule")
        
#         grooming_suggestions = [
#             "Pre-wedding Bridal Facial & Cleanup",
#             "Haircut & Beard Styling Session",
#             "Bridal Makeup Trial",
#             "Full Body Waxing & Polishing",
#             "Hair Spa & Scalp Treatment",
#             "Manicure & Pedicure Session",
#             "Skin Brightening / Glow Treatment",
#             "Sangeet / Reception Hairstyle Trial"
#         ]
        
#         selected_grooming_suggestion = st.selectbox("💡 Quick Grooming Suggestion", ["-- Select from suggestions or type below --"] + grooming_suggestions, key="grooming_sugg")
#         default_grooming_treatment = selected_grooming_suggestion if selected_grooming_suggestion != "-- Select from suggestions or type below --" else ""

#         with st.form("grooming_form"):
#             gc_cols = st.columns(3)
#             scheduled_date = gc_cols[0].date_input("Scheduled Date", value=date.today())
#             scheduled_time = gc_cols[1].time_input("Appointment Time", value=datetime.now().time())
#             treatment = gc_cols[2].text_input("Treatment / Activity Name", value=default_grooming_treatment, placeholder="e.g., Bridal facial")
            
#             salon_notes = st.text_input("Salon Name & Instructions", placeholder="e.g., Jawed Habib Salon, Koregaon Park")
            
#             if st.form_submit_button("➕ Schedule Grooming Event"):
#                 if is_configured() and treatment:
#                     target_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
                    
#                     # Combine date, time, and instructions cleanly into notes
#                     time_str = scheduled_time.strftime("%I:%M %p")
#                     combined_notes = f"📅 {scheduled_date.isoformat()} at {time_str} | Treatment: {treatment} | {salon_notes}".strip(" |")
                    
#                     insert_row("grooming", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": target_side,
#                         "notes": combined_notes
#                     })
#                     st.success("Grooming appointment with time added!")
#                     st.rerun()
                    
#         st.markdown("---")
#         grooming = filter_by_side(list_rows("grooming", st.session_state.wedding_id, limit=500))
#         if grooming:
#             grooming_table_data = []
#             for g in grooming:
#                 grooming_table_data.append({
#                     "Salon & Schedule Details": g.get('notes', g.get('description', '')),
#                     "Delete": False,
#                     "ID": g.get('id')
#                 })
            
#             edited_grooming_df = st.data_editor(
#                 pd.DataFrame(grooming_table_data)[["Salon & Schedule Details", "Delete"]],
#                 use_container_width=True,
#                 hide_index=True,
#                 key="grooming_table_editor"
#             )
            
#             if st.button("💾 Save Grooming Changes", key="save_grooming_table"):
#                 if is_configured():
#                     for idx, row in edited_grooming_df.iterrows():
#                         groom_id = grooming_table_data[idx]["ID"]
#                         if row["Delete"]:
#                             delete_row("grooming", groom_id)
#                     st.success("Grooming schedule updated successfully!")
#                     st.rerun()
#         else:
#             st.info("No grooming or salon sessions scheduled yet.")
# # ---------- Rituals ----------
# elif page == "🪔 Rituals":
#     st.title(f"🪔 Rituals & Guruji — {selected_profile} View")
#     tab1, tab2 = st.tabs(["🪔 Rituals & Samagri Tracker", "🕉️ Guruji & Pandit Coordination"])
    
#     with tab1:
#         st.markdown("### Ceremony & Puja Samagri Checklist")
        
#         ritual_suggestions = [
#             "Sakhar Puda (Engagement)",
#             "Kelvan / Devdakshina",
#             "Simant Puja (Welcome Ceremony)",
#             "Dev Devak & Gauri Har Puja",
#             "Halad Chadavane (Haldi)",
#             "Mangalashtak & Wedding Ceremony",
#             "Satyanarayan Mahapuja",
#             "Reception / Post-Wedding Party"
#         ]
        
#         all_samagri_suggestions = [
#             "Coconut (Shreephal)", "Betel Nuts (Supari)", "Betel Leaves (Paan)",
#             "Haldi (Turmeric Powder)", "Kumkum / Astha", "Akshata (Colored Rice)",
#             "Mango Leaves Toran", "Flower Garlands", "Camphor (Kapoor)",
#             "Incense Sticks (Agarbatti)", "Ghee & Cotton Wicks", "Panchamrut Ingredients"
#         ]
        
#         existing_rituals = filter_by_side(list_rows("rituals", st.session_state.wedding_id, limit=500))
#         added_ceremony_names = set()
        
#         for r in existing_rituals:
#             raw_n = r.get('notes') or ''
#             if "Ceremony:" in raw_n:
#                 for p in raw_n.split("||"):
#                     if "Ceremony:" in p:
#                         added_ceremony_names.add(p.replace("Ceremony:", "").strip().lower())
                        
#         available_ritual_suggestions = [s for s in ritual_suggestions if s.split("(")[0].strip().lower() not in added_ceremony_names]
        
#         selected_ritual_sugg = st.selectbox(
#             "💡 Quick Ceremony Template", 
#             ["-- Select a traditional ritual or type below --"] + available_ritual_suggestions, 
#             key="ritual_sugg"
#         )
#         default_ritual_name = selected_ritual_sugg if selected_ritual_sugg != "-- Select a traditional ritual or type below --" else ""

#         with st.form("ritual_form"):
#             ritual = st.text_input("Ritual / Ceremony Name", value=default_ritual_name, placeholder="e.g., Halad Chadavane")
            
#             st.markdown("##### 🛒 Select or Add Required Samagri Items")
#             selected_samagri = st.multiselect("Common Puja Items", all_samagri_suggestions, default=[])
#             custom_samagri = st.text_input("Additional Custom Items (comma separated)", placeholder="e.g., Silk vastra, Silver coin, specific sweets")
            
#             additional_notes = st.text_input("Muhurat / Location & Extra Notes", placeholder="e.g., Auspicious time: 10:30 AM at Banquet Hall")
            
#             if st.form_submit_button("➕ Add Ritual & Samagri List"):
#                 if is_configured() and ritual:
#                     clean_input_ritual = ritual.split("(")[0].strip().lower()
#                     is_duplicate = any(clean_input_ritual in existing_name for existing_name in added_ceremony_names)
                    
#                     if is_duplicate:
#                         st.error(f"⚠️ '{ritual}' has already been added! You can edit it from the list below instead.")
#                     else:
#                         current_side_val = st.session_state.get("selected_side", "bride")
                        
#                         all_items = selected_samagri.copy()
#                         if custom_samagri:
#                             all_items.extend([i.strip() for i in custom_samagri.split(",") if i.strip()])
                        
#                         samagri_str = " | ".join(all_items) if all_items else "None specified"
#                         combined_notes = f"Ceremony: {ritual} || Samagri Items: {samagri_str} || Notes: {additional_notes}".strip(" ||")
                        
#                         insert_row("rituals", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": current_side_val if current_side_val != "both" else "common",
#                             "notes": combined_notes
#                         })
#                         st.success("Ritual and Samagri checklist added successfully!")
#                         st.rerun()
                    
#         st.markdown("---")
#         if existing_rituals:
#             for r in existing_rituals:
#                 raw_notes = r.get('notes') or ''
#                 r_id = r.get('id')
                
#                 ceremony_name = "Ceremony"
#                 samagri_items = []
#                 extra_notes = ""
                
#                 if "Ceremony:" in raw_notes:
#                     parts = raw_notes.split("||")
#                     for p in parts:
#                         if "Ceremony:" in p:
#                             ceremony_name = p.replace("Ceremony:", "").strip()
#                         elif "Samagri Items:" in p:
#                             s_text = p.replace("Samagri Items:", "").strip()
#                             samagri_items = [item.strip() for item in s_text.split("|") if item.strip()]
#                         elif "Notes:" in p:
#                             extra_notes = p.replace("Notes:", "").strip()
#                 else:
#                     ceremony_name = raw_notes[:40]
#                     samagri_items = [raw_notes]

#                 with st.expander(f"🪔 {ceremony_name}", expanded=False):
#                     if samagri_items:
#                         st.markdown("**🛒 Required Samagri:**")
#                         for item in samagri_items:
#                             st.markdown(f"* {item}")
#                     if extra_notes:
#                         st.markdown(f"**📝 Notes / Muhurat:** {extra_notes}")
                    
#                     st.markdown("---")
#                     st.markdown("###### ✏️ Edit Ceremony Details")
#                     with st.form(key=f"edit_ritual_form_{r_id}"):
#                         edit_ceremony = st.text_input("Ceremony Name", value=ceremony_name, key=f"edit_c_name_{r_id}")
                        
#                         default_selected = [i for i in samagri_items if i in all_samagri_suggestions]
#                         edit_samagri = st.multiselect("Select Samagri Items", all_samagri_suggestions, default=default_selected, key=f"edit_samagri_{r_id}")
                        
#                         other_customs = [i for i in samagri_items if i not in all_samagri_suggestions]
#                         edit_custom = st.text_input("Additional Custom Items (comma separated)", value=", ".join(other_customs), key=f"edit_custom_{r_id}")
                        
#                         edit_notes = st.text_input("Notes / Muhurat", value=extra_notes, key=f"edit_notes_{r_id}")
                        
#                         col_save, col_del = st.columns(2)
#                         is_updated = col_save.form_submit_button("💾 Update Ceremony")
#                         is_deleted = col_del.form_submit_button("🗑️ Delete Ceremony")
                        
#                         if is_updated:
#                             if is_configured() and edit_ceremony:
#                                 final_items = edit_samagri.copy()
#                                 if edit_custom:
#                                     final_items.extend([i.strip() for i in edit_custom.split(",") if i.strip()])
                                
#                                 new_samagri_str = " | ".join(final_items) if final_items else "None specified"
#                                 new_combined_notes = f"Ceremony: {edit_ceremony} || Samagri Items: {new_samagri_str} || Notes: {edit_notes}".strip(" ||")
                                
#                                 update_row("rituals", r_id, {"notes": new_combined_notes})
#                                 st.success("Ritual updated successfully!")
#                                 st.rerun()
                                
#                         if is_deleted:
#                             if is_configured():
#                                 delete_row("rituals", r_id)
#                                 st.success("Ritual deleted!")
#                                 st.rerun()
#         else:
#             st.info("No rituals logged yet. Use the form above to plan your ceremonies and track required items.")

#     with tab2:
#         st.markdown("### Guruji / Pandit Ji Directory & Dakshina")
        
#         with st.form("guruji_form"):
#             gc_cols = st.columns(3)
#             guru = gc_cols[0].text_input("Guruji Name", placeholder="e.g., Joshi Guruji")
#             phone = gc_cols[1].text_input("Phone Number (Digits only)", placeholder="e.g., 9876543210")
#             fee = gc_cols[2].number_input("Dakshina / Fee (₹)", min_value=0.0, step=500.0, format="%.2f")
            
#             notes = st.text_input("Logistics Notes", placeholder="e.g., Samagri list provided, transport required")
            
#             if st.form_submit_button("➕ Save Guruji"):
#                 phone_clean = ''.join(filter(str.isdigit, phone))
#                 if not guru:
#                     st.error("Please enter Guruji's name.")
#                 elif not phone_clean or len(phone_clean) < 10:
#                     st.error("⚠️ Invalid phone number! Please enter a valid phone number with at least 10 digits.")
#                 else:
#                     if is_configured():
#                         combined_guruji_data = f"Guruji: {guru} || Phone: {phone} || Dakshina/Fee: ₹{fee:,.2f} || Notes: {notes}".strip(" ||")
#                         current_side_val = st.session_state.get("selected_side", "bride")
                        
#                         insert_row("guruji", {
#                             "wedding_id": st.session_state.wedding_id,
#                             "side": current_side_val if current_side_val != "both" else "common",
#                             "notes": combined_guruji_data
#                         })
#                         st.success("Guruji saved successfully!")
#                         st.rerun()
                    
#         st.markdown("---")
#         guruji = filter_by_side(list_rows("guruji", st.session_state.wedding_id, limit=100))
        
#         if guruji:
#             for g in guruji:
#                 raw_g_notes = g.get('notes') or ''
#                 g_id = g.get('id')
                
#                 g_name = "Guruji"
#                 g_phone = "N/A"
#                 g_fee = "N/A"
#                 g_notes = ""
                
#                 if "Guruji:" in raw_g_notes:
#                     g_parts = raw_g_notes.split("||")
#                     for gp in g_parts:
#                         if "Guruji:" in gp:
#                             g_name = gp.replace("Guruji:", "").strip()
#                         elif "Phone:" in gp:
#                             g_phone = gp.replace("Phone:", "").strip()
#                         elif "Dakshina/Fee:" in gp:
#                             g_fee = gp.replace("Dakshina/Fee:", "").strip()
#                         elif "Notes:" in gp:
#                             g_notes = gp.replace("Notes:", "").strip()
#                 else:
#                     g_name = raw_g_notes[:40] if raw_g_notes else "Guruji"

#                 with st.expander(f"🕉️ {g_name} ({g_fee})", expanded=False):
#                     with st.form(key=f"edit_guruji_form_{g_id}"):
#                         eg_guru = st.text_input("Guruji Name", value=g_name, key=f"eg_guru_{g_id}")
#                         eg_phone = st.text_input("Phone Number", value=g_phone, key=f"eg_phone_{g_id}")
#                         eg_fee_str = st.text_input("Dakshina / Fee", value=g_fee, key=f"eg_fee_{g_id}")
#                         eg_notes = st.text_input("Notes", value=g_notes, key=f"eg_notes_{g_id}")
                        
#                         eg_save, eg_del = st.columns(2)
#                         is_g_updated = eg_save.form_submit_button("💾 Update Guruji")
#                         is_g_deleted = eg_del.form_submit_button("🗑️ Remove Guruji")
                        
#                         if is_g_updated:
#                             phone_digits = ''.join(filter(str.isdigit, eg_phone))
#                             if not phone_digits or len(phone_digits) < 10:
#                                 st.error("⚠️ Invalid phone number! Must be at least 10 digits.")
#                             else:
#                                 if is_configured():
#                                     new_combined_guruji = f"Guruji: {eg_guru} || Phone: {eg_phone} || Dakshina/Fee: {eg_fee_str} || Notes: {eg_notes}".strip(" ||")
#                                     update_row("guruji", g_id, {"notes": new_combined_guruji})
#                                     st.success("Guruji details updated successfully!")
#                                     st.rerun()
                                    
#                         if is_g_deleted:
#                             if is_configured():
#                                 delete_row("guruji", g_id)
#                                 st.success("Guruji removed!")
#                                 st.rerun()
#         else:
#             st.info("No Guruji or priest details added yet.")

# # ---------- Logistics ----------
# elif page == "🎪 Logistics":
#     st.title(f"🎪 Logistics & Venue Management — {selected_profile} View")
    
#     # Pre-configured intelligent category-wise suggestions for wedding logistics
#     logistics_templates = {
#         "Tent & Setup": [
#             "Main Mandap Structure & Setup",
#             "Weatherproofing / Waterproof Tent Cover",
#             "Stage Backdrop & Seating Sofa for Couple",
#             "Dining Area Tables & Chair Arrangements",
#             "Green Rooms / Changing Rooms for Bride & Groom",
#             "Power Generators & Backup Lighting"
#         ],
#         "Decoration & Lighting": [
#             "Entrance Floral Arch & Rangoli Setup",
#             "Warm Fairy Lights & Canopy Ceiling Drapes",
#             "Traditional Samai Lamps & Flower Pathways",
#             "Photo Booth Backdrop with Props",
#             "Mandap Floral Pillar Arrangements"
#         ],
#         "Transport & Parking": [
#             "Vintage Car / Luxury Car for Groom's Entry",
#             "Bus / Cab Coordination for Outstation Guests",
#             "Airport Pickup & Drop Schedule",
#             "Valet Parking Signage & Attendants",
#             "Dedicated Parking Space Marking"
#         ],
#         "Welcome Desk & Hospitality": [
#             "Welcome Hamper / Swag Bags for Guests",
#             "Traditional Welcome Drinks Counter",
#             "Rose Water & Ittar Sprayer at Entrance",
#             "Guest Directory & Sign-in Book",
#             "Umbrellas & Sunshades at Gate"
#         ],
#         "Gifts & Favors (Return Gifts)": [
#             "Silver Coins / Kinds for Close Relatives",
#             "Traditional Thamboolam Bags (Coconut, Supari, Paan)",
#             "Return Gift Boxes for Guests",
#             "Haldi/Mehendi Giveaway Favors",
#             "Kids Return Activity Kits"
#         ],
#         "Emergency Kit & Utilities": [
#             "First Aid Box & Basic Medications (Painkillers, Antacids, Band-Aids)",
#             "Safety Pins, Bitch Pins, & Sewing Kit for Wardrobe Malfunctions",
#             "Tissue Papers, Wet Wipes, & Hand Sanitizers",
#             "Mobile Phone Charging Station & Multi-pin Cables",
#             "Umbrellas & Extra Slippers / Flip-flops"
#         ]
#     }

#     with st.form("logistics_form"):
#         st.markdown("### ➕ Add Logistics / Event Item")
#         cat_cols = st.columns(2)
#         category = cat_cols[0].selectbox(
#             "Category", 
#             ["Tent & Setup", "Decoration & Lighting", "Transport & Parking", "Welcome Desk & Hospitality", "Gifts & Favors (Return Gifts)", "Emergency Kit & Utilities", "Custom"]
#         )
        
#         available_item_suggestions = logistics_templates.get(category, [])
#         selected_item_sugg = cat_cols[1].selectbox(
#             "💡 Quick Suggestion (Optional)", 
#             ["-- Select suggestion or type custom below --"] + available_item_suggestions
#         )
        
#         default_item_name = selected_item_sugg if selected_item_sugg != "-- Select suggestion or type custom below --" else ""

#         item = st.text_input("Item / Requirement Name", value=default_item_name, placeholder="e.g., Entrance Floral Arch")
        
#         det_cols = st.columns(3)
#         owner = det_cols[0].text_input("Responsible Person / Vendor", placeholder="e.g., Sharma Decorators")
#         status = det_cols[1].selectbox("Status", ["Planned", "Booked / Confirmed", "In Progress", "Done"])
#         cost = det_cols[2].number_input("Estimated Cost (₹)", min_value=0.0, step=1000.0, format="%.2f")
        
#         notes = st.text_input("Logistics Notes / Venue Details", placeholder="e.g., Delivery required by 6:00 AM before guest arrival")
        
#         if st.form_submit_button("➕ Save Logistics Item"):
#             if is_configured() and item:
#                 current_side_val = st.session_state.get("selected_side", "bride")
                
#                 # Pack ALL details into the single 'notes' column
#                 combined_logistics_notes = f"Category: {category} || Item: {item} || Owner: {owner} || Status: {status} || Cost: ₹{cost:,.2f} || Notes: {notes}".strip(" ||")
                
#                 insert_row("logistics", {
#                     "wedding_id": st.session_state.wedding_id,
#                     "side": current_side_val if current_side_val != "both" else "common",
#                     "notes": combined_logistics_notes
#                 })
#                 st.success("Logistics item added successfully!")
#                 st.rerun()

#     st.markdown("---")
#     st.markdown("### 📋 Logistics & Venue Checklist Directory")
    
#     logistics = filter_by_side(list_rows("logistics", st.session_state.wedding_id, limit=500))
    
#     if logistics:
#         table_data = []
#         for l in logistics:
#             l_id = l.get('id')
#             raw_l_notes = l.get('notes') or ''
            
#             parsed_category = "General"
#             parsed_item = "Unnamed Item"
#             parsed_owner = ""
#             parsed_status = "Planned"
#             parsed_cost = "₹0.00"
#             parsed_notes = ""
            
#             # Unpack the fields from the single notes column
#             if "||" in raw_l_notes or ":" in raw_l_notes:
#                 l_parts = raw_l_notes.split("||")
#                 for lp in l_parts:
#                     lp_stripped = lp.strip()
#                     if lp_stripped.startswith("Category:"):
#                         parsed_category = lp_stripped.replace("Category:", "").strip()
#                     elif lp_stripped.startswith("Item:"):
#                         parsed_item = lp_stripped.replace("Item:", "").strip()
#                     elif lp_stripped.startswith("Owner:"):
#                         parsed_owner = lp_stripped.replace("Owner:", "").strip()
#                     elif lp_stripped.startswith("Status:"):
#                         parsed_status = lp_stripped.replace("Status:", "").strip()
#                     elif lp_stripped.startswith("Cost:"):
#                         parsed_cost = lp_stripped.replace("Cost:", "").strip()
#                     elif lp_stripped.startswith("Notes:"):
#                         parsed_notes = lp_stripped.replace("Notes:", "").strip()
#             else:
#                 # Fallback for old simple text data
#                 parsed_item = raw_l_notes[:50]
            
#             table_data.append({
#                 "Category": parsed_category,
#                 "Item / Requirement": parsed_item,
#                 "Responsible Person": parsed_owner,
#                 "Status": parsed_status,
#                 "Est. Cost": parsed_cost,
#                 "Notes": parsed_notes,
#                 "Delete": False,
#                 "ID": l_id
#             })
        
#         edited_logistics_df = st.data_editor(
#             pd.DataFrame(table_data)[["Category", "Item / Requirement", "Responsible Person", "Status", "Est. Cost", "Notes", "Delete"]],
#             use_container_width=True,
#             hide_index=True,
#             key="logistics_table_editor"
#         )
        
#         if st.button("💾 Save Logistics Updates", key="save_logistics_table"):
#             if is_configured():
#                 for idx, row in edited_logistics_df.iterrows():
#                     l_id = table_data[idx]["ID"]
#                     if row["Delete"]:
#                         delete_row("logistics", l_id)
#                     else:
#                         updated_cat = row["Category"]
#                         updated_item = row["Item / Requirement"]
#                         updated_owner = row["Responsible Person"]
#                         updated_status = row["Status"]
#                         updated_cost = row["Est. Cost"]
#                         updated_notes_text = row["Notes"]
                        
#                         # Re-pack it exactly as we saved it
#                         new_notes_string = f"Category: {updated_cat} || Item: {updated_item} || Owner: {updated_owner} || Status: {updated_status} || Cost: {updated_cost} || Notes: {updated_notes_text}".strip(" ||")
                        
#                         update_row("logistics", l_id, {
#                             "notes": new_notes_string
#                         })
#                 st.success("Logistics updated successfully!")
#                 st.rerun()
#     else:
#         st.info("No logistics or venue items added yet. Use the form above to build your plan.")

# # ---------- Info, Stays & Memories ----------
# elif page == "📋 Info, Stays & Memories":
#     st.title(f"📋 Info, Stays & Memories — {selected_profile} View")
    
#     tab_hub, tab_trans, tab_contacts, tab_mem = st.tabs([
#         "🏨 Hotels & Venues", 
#         "🚗 Travel & Parking", 
#         "📞 Emergency & Helplines",
#         "📸 Media & Album Links"
#     ])
    
#     with tab_hub:
#         st.markdown("### 🏨 Hotels & Venue Directory")
#         st.markdown("Keep all important hotel addresses, room allocation lists, and Google Maps location links handy for family and outstation guests.")
        
#         with st.form("hotel_form"):
#             h_cols = st.columns(2)
#             hotel_name = h_cols[0].text_input("Hotel / Accommodation Name", placeholder="e.g., Hotel Sheraton Grand")
#             map_link = h_cols[1].text_input("Google Maps Location Link", placeholder="https://maps.app.goo.gl/...")
            
#             loc_cols = st.columns(2)
#             contact_person = loc_cols[0].text_input("Hotel Contact / Desk Manager", placeholder="e.g., Manager Mr. Kulkarni")
#             contact_number = loc_cols[1].text_input("Contact Number", placeholder="e.g., 9876543210")
            
#             hotel_notes = st.text_input("Room Details / Check-in Info", placeholder="e.g., Check-in at 12 PM, Rooms 201-210 booked for family")
            
#             if st.form_submit_button("➕ Save Hotel / Venue Details"):
#                 if is_configured() and hotel_name:
#                     clean_contact_num = contact_number.strip()
#                     if clean_contact_num:
#                         digits_only = "".join([c for c in clean_contact_num if c.isdigit()])
#                         if not digits_only or len(digits_only) != len(clean_contact_num) or not (7 <= len(digits_only) <= 15):
#                             st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                             st.stop()

#                     current_side_val = st.session_state.get("selected_side", "bride")
                    
#                     combined_hotel_notes = f"RecordType: Hotel || HotelName: {hotel_name} || MapURL: {map_link} || ContactPerson: {contact_person} || ContactNumber: {contact_number} || Notes: {hotel_notes}".strip(" ||")
                    
#                     insert_row("photography", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": current_side_val if current_side_val != "both" else "common",
#                         "notes": combined_hotel_notes
#                     })
#                     st.success("Hotel and venue information saved successfully!")
#                     st.rerun()
                    
#         st.markdown("---")
#         st.markdown("### 📍 Saved Hotels & Venue Directory")
        
#         all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
#         hotels = [r for r in all_records if "RecordType: Hotel" in (r.get('notes') or '') or "HotelName:" in (r.get('notes') or '')]
        
#         if hotels:
#             for h in hotels:
#                 h_id = h.get('id')
#                 raw_h_notes = h.get('notes') or ''
                
#                 h_name = "Hotel Stay"
#                 h_map = ""
#                 h_contact_person = ""
#                 h_contact_num = ""
#                 h_notes = ""
                
#                 for part in raw_h_notes.split("||"):
#                     ps = part.strip()
#                     if ps.startswith("HotelName:"):
#                         h_name = ps.replace("HotelName:", "").strip()
#                     elif ps.startswith("MapURL:"):
#                         h_map = ps.replace("MapURL:", "").strip()
#                     elif ps.startswith("ContactPerson:"):
#                         h_contact_person = ps.replace("ContactPerson:", "").strip()
#                     elif ps.startswith("ContactNumber:"):
#                         h_contact_num = ps.replace("ContactNumber:", "").strip()
#                     elif ps.startswith("Contact:"): # Backward compatibility
#                         h_contact_person = ps.replace("Contact:", "").strip()
#                     elif ps.startswith("Notes:"):
#                         h_notes = ps.replace("Notes:", "").strip()

#                 display_contact = f"{h_contact_person} ({h_contact_num})" if h_contact_num else h_contact_person

#                 with st.expander(f"🏨 {h_name}", expanded=False):
#                     if h_map:
#                         st.markdown(f"🗺️ **[Open Location in Google Maps]({h_map})**")
#                     if display_contact:
#                         st.markdown(f"📞 **Contact Desk:** {display_contact}")
#                     if h_notes:
#                         st.markdown(f"📝 **Details:** {h_notes}")
                        
#                     st.markdown("---")
#                     st.markdown("###### ✏️ Edit Hotel / Venue Information")
#                     with st.form(key=f"edit_hotel_form_{h_id}"):
#                         eh_name = st.text_input("Hotel / Venue Name", value=h_name, key=f"eh_name_{h_id}")
#                         eh_map = st.text_input("Google Maps Link", value=h_map, key=f"eh_map_{h_id}")
#                         eh_cp = st.text_input("Contact Person", value=h_contact_person, key=f"eh_cp_{h_id}")
#                         eh_cnum = st.text_input("Contact Number", value=h_contact_num, key=f"eh_cnum_{h_id}")
#                         eh_notes = st.text_input("Notes / Room Info", value=h_notes, key=f"eh_notes_{h_id}")
                        
#                         col_hs, col_hd = st.columns(2)
#                         if col_hs.form_submit_button("💾 Update Hotel"):
#                             if is_configured() and eh_name:
#                                 clean_eh_cnum = eh_cnum.strip()
#                                 if clean_eh_cnum:
#                                     digits_only = "".join([c for c in clean_eh_cnum if c.isdigit()])
#                                     if not digits_only or len(digits_only) != len(clean_eh_cnum) or not (7 <= len(digits_only) <= 15):
#                                         st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                                         st.stop()

#                                 new_h_notes = f"RecordType: Hotel || HotelName: {eh_name} || MapURL: {eh_map} || ContactPerson: {eh_cp} || ContactNumber: {eh_cnum} || Notes: {eh_notes}".strip(" ||")
#                                 update_row("photography", h_id, {"notes": new_h_notes})
#                                 st.success("Hotel details updated successfully!")
#                                 st.rerun()
#                         if col_hd.form_submit_button("🗑️ Delete Hotel"):
#                             if is_configured():
#                                 delete_row("photography", h_id)
#                                 st.success("Hotel details removed!")
#                                 st.rerun()
#         else:
#             st.info("No hotel stays or venue locations logged yet. Use the form above to pin locations and share maps with family.")

#     with tab_trans:
#         st.markdown("### 🚗 Travel, Pickup & Parking Information")
#         st.markdown("Share cab coordination schedules, airport pickup instructions, and designated parking directions for guests arriving from outstation.")
        
#         with st.form("travel_info_form"):
#             t_cols = st.columns(2)
#             travel_title = t_cols[0].text_input("Title / Route", placeholder="e.g., Airport Pickup Coordinator - Terminal 2")
#             travel_map = t_cols[1].text_input("Important Pin / Maps Link (Optional)", placeholder="https://maps.app.goo.gl/...")
            
#             t_det = st.columns(2)
#             driver_name = t_det[0].text_input("Coordinator / Driver Name", placeholder="e.g., Ramesh Kumar")
#             driver_phone = t_det[1].text_input("Coordinator / Driver Phone", placeholder="e.g., 9876543210")
            
#             travel_notes = st.text_input("Schedule / Instructions", placeholder="e.g., Guest flight arrives at 6:30 PM. Placard name: Sharma Family")
            
#             if st.form_submit_button("➕ Save Travel Info"):
#                 if is_configured() and travel_title:
#                     clean_phone = driver_phone.strip()
#                     if clean_phone:
#                         digits_only = "".join([c for c in clean_phone if c.isdigit()])
#                         if not digits_only or len(digits_only) != len(clean_phone) or not (7 <= len(digits_only) <= 15):
#                             st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                             st.stop()

#                     current_side_val = st.session_state.get("selected_side", "bride")
                    
#                     combined_travel_notes = f"RecordType: Travel || TravelTitle: {travel_title} || DriverName: {driver_name} || DriverPhone: {driver_phone} || MapURL: {travel_map} || Notes: {travel_notes}".strip(" ||")
                    
#                     insert_row("photography", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": current_side_val if current_side_val != "both" else "common",
#                         "notes": combined_travel_notes
#                     })
#                     st.success("Travel information saved successfully!")
#                     st.rerun()
                    
#         st.markdown("---")
#         st.markdown("### 📋 Saved Travel & Pickup Instructions")
        
#         all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
#         travel_items = [r for r in all_records if "RecordType: Travel" in (r.get('notes') or '')]
        
#         if travel_items:
#             for ti in travel_items:
#                 ti_id = ti.get('id')
#                 raw_ti_notes = ti.get('notes') or ''
                
#                 t_title = "Travel Info"
#                 t_driver_name = ""
#                 t_driver_phone = ""
#                 t_map = ""
#                 t_notes = ""
                
#                 for part in raw_ti_notes.split("||"):
#                     ps = part.strip()
#                     if ps.startswith("TravelTitle:"):
#                         t_title = ps.replace("TravelTitle:", "").strip()
#                     elif ps.startswith("DriverName:"):
#                         t_driver_name = ps.replace("DriverName:", "").strip()
#                     elif ps.startswith("DriverPhone:"):
#                         t_driver_phone = ps.replace("DriverPhone:", "").strip()
#                     elif ps.startswith("Contact:"): # Backward compatibility
#                         t_driver_phone = ps.replace("Contact:", "").strip()
#                     elif ps.startswith("MapURL:"):
#                         t_map = ps.replace("MapURL:", "").strip()
#                     elif ps.startswith("Notes:"):
#                         t_notes = ps.replace("Notes:", "").strip()

#                 display_driver = f"{t_driver_name} ({t_driver_phone})" if t_driver_phone else t_driver_name

#                 with st.expander(f"🚗 {t_title}", expanded=False):
#                     if display_driver:
#                         st.markdown(f"📞 **Contact / Vendor:** {display_driver}")
#                     if t_map:
#                         st.markdown(f"🗺️ **[Open Location / Pin Link]({t_map})**")
#                     if t_notes:
#                         st.markdown(f"📝 **Instructions:** {t_notes}")
                        
#                     st.markdown("---")
#                     st.markdown("###### ✏️ Edit Travel Info")
#                     with st.form(key=f"edit_travel_form_{ti_id}"):
#                         et_title = st.text_input("Title / Route", value=t_title, key=f"et_title_{ti_id}")
#                         et_dname = st.text_input("Coordinator / Driver Name", value=t_driver_name, key=f"et_dname_{ti_id}")
#                         et_dphone = st.text_input("Coordinator / Driver Phone", value=t_driver_phone, key=f"et_dphone_{ti_id}")
#                         et_map = st.text_input("Map Link", value=t_map, key=f"et_map_{ti_id}")
#                         et_notes = st.text_input("Instructions", value=t_notes, key=f"et_notes_{ti_id}")
                        
#                         col_ts, col_td = st.columns(2)
#                         if col_ts.form_submit_button("💾 Update Travel"):
#                             if is_configured() and et_title:
#                                 clean_et_phone = et_dphone.strip()
#                                 if clean_et_phone:
#                                     digits_only = "".join([c for c in clean_et_phone if c.isdigit()])
#                                     if not digits_only or len(digits_only) != len(clean_et_phone) or not (7 <= len(digits_only) <= 15):
#                                         st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                                         st.stop()

#                                 new_t_notes = f"RecordType: Travel || TravelTitle: {et_title} || DriverName: {et_dname} || DriverPhone: {et_dphone} || MapURL: {et_map} || Notes: {et_notes}".strip(" ||")
#                                 update_row("photography", ti_id, {"notes": new_t_notes})
#                                 st.success("Travel details updated successfully!")
#                                 st.rerun()
#                         if col_td.form_submit_button("🗑️ Delete Travel"):
#                             if is_configured():
#                                 delete_row("photography", ti_id)
#                                 st.success("Travel detail removed!")
#                                 st.rerun()
#         else:
#             st.info("No travel or pickup details added yet. Use the form above to coordinate transit.")

#     with tab_contacts:
#         st.markdown("### 📞 Emergency & Family Helpline Directory")
#         st.markdown("Keep key emergency phone numbers handy (e.g., event coordinators, medical assistance, caterer lead, and key family members managing operations).")
        
#         with st.form("emergency_contact_form"):
#             c_cols = st.columns(2)
#             contact_name = c_cols[0].text_input("Contact Name", placeholder="e.g., Event Manager - Mr. Patil")
#             phone_number = c_cols[1].text_input("Phone Number", placeholder="e.g., 9876543210")
            
#             alt_info = st.text_input("Alternative Info / Availability / Role", placeholder="e.g., Available 24/7 at Banquet Entrance")
            
#             if st.form_submit_button("➕ Save Helpline Contact"):
#                 if is_configured() and contact_name and phone_number:
#                     clean_phone = phone_number.strip()
#                     digits_only = "".join([c for c in clean_phone if c.isdigit()])
#                     if not digits_only or len(digits_only) != len(clean_phone) or not (7 <= len(digits_only) <= 15):
#                         st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                         st.stop()

#                     current_side_val = st.session_state.get("selected_side", "bride")
                    
#                     combined_contact_notes = f"RecordType: Contact || ContactName: {contact_name} || Phone: {phone_number} || Notes: {alt_info}".strip(" ||")
                    
#                     insert_row("photography", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": current_side_val if current_side_val != "both" else "common",
#                         "notes": combined_contact_notes
#                     })
#                     st.success("Emergency helpline contact saved successfully!")
#                     st.rerun()
                    
#         st.markdown("---")
#         st.markdown("### 📋 Saved Helpline Contacts")
        
#         all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
#         contacts = [r for r in all_records if "RecordType: Contact" in (r.get('notes') or '')]
        
#         if contacts:
#             for co in contacts:
#                 co_id = co.get('id')
#                 raw_co_notes = co.get('notes') or ''
                
#                 c_name = "Contact"
#                 c_phone = ""
#                 c_notes = ""
                
#                 for part in raw_co_notes.split("||"):
#                     ps = part.strip()
#                     if ps.startswith("ContactName:"):
#                         c_name = ps.replace("ContactName:", "").strip()
#                     elif ps.startswith("Phone:"):
#                         c_phone = ps.replace("Phone:", "").strip()
#                     elif ps.startswith("Notes:"):
#                         c_notes = ps.replace("Notes:", "").strip()

#                 with st.expander(f"📞 {c_name} — 📱 {c_phone}", expanded=False):
#                     if c_notes:
#                         st.markdown(f"📝 **Details / Availability:** {c_notes}")
                        
#                     st.markdown("---")
#                     st.markdown("###### ✏️ Edit Contact Details")
#                     with st.form(key=f"edit_contact_form_{co_id}"):
#                         ec_name = st.text_input("Contact Name", value=c_name, key=f"ec_name_{co_id}")
#                         ec_phone = st.text_input("Phone Number", value=c_phone, key=f"ec_phone_{co_id}")
#                         ec_notes = st.text_input("Availability / Notes", value=c_notes, key=f"ec_notes_{co_id}")
                        
#                         col_cs, col_cd = st.columns(2)
#                         if col_cs.form_submit_button("💾 Update Contact"):
#                             if is_configured() and ec_name:
#                                 clean_ec_phone = ec_phone.strip()
#                                 ec_digits = "".join([c for c in clean_ec_phone if c.isdigit()])
#                                 if not ec_digits or len(ec_digits) != len(clean_ec_phone) or not (7 <= len(ec_digits) <= 15):
#                                     st.error("Please enter a valid numeric phone number containing between 7 and 15 digits.")
#                                     st.stop()

#                                 new_c_notes = f"RecordType: Contact || ContactName: {ec_name} || Phone: {ec_phone} || Notes: {ec_notes}".strip(" ||")
#                                 update_row("photography", co_id, {"notes": new_c_notes})
#                                 st.success("Contact details updated successfully!")
#                                 st.rerun()
#                         if col_cd.form_submit_button("🗑️ Delete Contact"):
#                             if is_configured():
#                                 delete_row("photography", co_id)
#                                 st.success("Contact removed!")
#                                 st.rerun()
#         else:
#             st.info("No helpline contacts added yet. Use the form above to log emergency numbers.")

#     with tab_mem:
#         st.markdown("### 🌐 Shared Media & Album Links")
#         st.markdown("Drop your Google Drive, Google Photos, or shared cloud folder links here after ceremonies so family and guests can easily upload or access photos and videos.")
        
#         with st.form("album_form"):
#             ac_cols = st.columns(2)
#             album_title = ac_cols[0].text_input("Album / Ceremony Name", placeholder="e.g., Haldi Ceremony - Mobile Uploads")
#             album_type = ac_cols[1].selectbox("Platform", ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"])
            
#             link_cols = st.columns(2)
#             album_url = link_cols[0].text_input("Shared Link URL", placeholder="https://photos.app.goo.gl/...")
#             shared_by = link_cols[1].text_input("Shared By / Family Member", placeholder="e.g., Rahul Mama")
            
#             album_notes = st.text_input("Description / Instructions", placeholder="e.g., Please upload your phone pictures here after the event!")
            
#             if st.form_submit_button("➕ Add Shared Album Link"):
#                 if is_configured() and album_title and album_url:
#                     current_side_val = st.session_state.get("selected_side", "bride")
                    
#                     combined_album_notes = f"RecordType: Album || AlbumTitle: {album_title} || Type: {album_type} || URL: {album_url} || Author: {shared_by} || Notes: {album_notes}".strip(" ||")
                    
#                     insert_row("photography", {
#                         "wedding_id": st.session_state.wedding_id,
#                         "side": current_side_val if current_side_val != "both" else "common",
#                         "notes": combined_album_notes
#                     })
#                     st.success("Shared album link added successfully!")
#                     st.rerun()
                    
#         st.markdown("---")
#         st.markdown("### 📂 Active Family Album Links")
        
#         all_records = filter_by_side(list_rows("photography", st.session_state.wedding_id, limit=500))
#         albums = [r for r in all_records if "RecordType: Album" in (r.get('notes') or '') or ("AlbumTitle:" in (r.get('notes') or '') and "HotelName:" not in (r.get('notes') or '') and "TravelInfo:" not in (r.get('notes') or '') and "ContactName:" not in (r.get('notes') or ''))]
        
#         if albums:
#             for alb in albums:
#                 alb_id = alb.get('id')
#                 raw_alb_notes = alb.get('notes') or ''
                
#                 a_title = "Shared Album"
#                 a_type = "Google Photos"
#                 a_url = ""
#                 a_author = "Family"
#                 a_notes = ""
                
#                 for part in raw_alb_notes.split("||"):
#                     ps = part.strip()
#                     if ps.startswith("AlbumTitle:"):
#                         a_title = ps.replace("AlbumTitle:", "").strip()
#                     elif ps.startswith("Type:"):
#                         a_type = ps.replace("Type:", "").strip()
#                     elif ps.startswith("URL:"):
#                         a_url = ps.replace("URL:", "").strip()
#                     elif ps.startswith("Author:"):
#                         a_author = ps.replace("Author:", "").strip()
#                     elif ps.startswith("Notes:"):
#                         a_notes = ps.replace("Notes:", "").strip()

#                 with st.expander(f"📁 {a_title} ({a_type}) — Shared by: {a_author or 'Family'}", expanded=False):
#                     if a_url:
#                         st.markdown(f"🔗 **[Click here to open album / upload photos]({a_url})**")
#                     if a_notes:
#                         st.markdown(f"📝 **Notes:** {a_notes}")
                        
#                     st.markdown("---")
#                     st.markdown("###### ✏️ Edit Album Link")
#                     with st.form(key=f"edit_album_form_{alb_id}"):
#                         e_title = st.text_input("Album Name", value=a_title, key=f"e_title_{alb_id}")
#                         e_type = st.selectbox("Platform", ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"], index=["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"].index(a_type) if a_type in ["Google Photos", "Google Drive", "OneDrive / Dropbox", "Other Link"] else 0, key=f"e_type_{alb_id}")
#                         e_url = st.text_input("Link URL", value=a_url, key=f"e_url_{alb_id}")
#                         e_author = st.text_input("Shared By", value=a_author, key=f"e_author_{alb_id}")
#                         e_notes = st.text_input("Notes", value=a_notes, key=f"e_notes_{alb_id}")
                        
#                         col_s, col_d = st.columns(2)
#                         if col_s.form_submit_button("💾 Update Album"):
#                             if is_configured() and e_title:
#                                 new_alb_notes = f"RecordType: Album || AlbumTitle: {e_title} || Type: {e_type} || URL: {e_url} || Author: {e_author} || Notes: {e_notes}".strip(" ||")
#                                 update_row("photography", alb_id, {"notes": new_alb_notes})
#                                 st.success("Album link updated successfully!")
#                                 st.rerun()
#                         if col_d.form_submit_button("🗑️ Delete Album"):
#                             if is_configured():
#                                 delete_row("photography", alb_id)
#                                 st.success("Album link removed!")
#                                 st.rerun()
#         else:
#             st.info("No shared albums added yet. Use the form above to add Google Drive or Google Photos links.")

# # # ---------- Settings ----------
# # elif page == "⚙️ Settings":
# #     st.title("⚙️ Settings")
# #     st.subheader("💒 Profile Mode Active")
# #     st.write(f"Currently viewing: **{selected_profile}**")
# #     st.subheader("📥 Excel Import / 📤 Excel Export")
# #     st.info("The project includes a safe Excel import/export service. First configure Supabase and run the schema. Then use the importer script to map your actual bride/groom workbook sheets into the corresponding tables.")
# #     st.code("python tools/import_excel.py --groom path/to/groom.xlsx --bride path/to/bride.xlsx", language="bash")
# #     st.code("python tools/export_excel.py --output wedding_backup.xlsx", language="bash")
# #     st.subheader("Wedding Settings")
# #     st.write(f"Wedding date: **{wd.strftime('%d %B %Y')}**")
# #     st.write("Wedding ID:", st.session_state.wedding_id)


import streamlit as st
from datetime import date, datetime
import pandas as pd
from services.supabase_client import get_client, is_configured
import re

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
    list_rows, insert_row, update_row, delete_row, count_rows,
    wedding_date, wedding_name
)

st.set_page_config(
    page_title="Our Wedding",
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme ----------
st.markdown("""
<style>
:root { --ivory:#fbf7f0; --maroon:#7b263a; --saffron:#d9822b; --green:#4d6b57; --gold:#b28a3b; }
.stApp { background: var(--ivory); }
[data-testid="stSidebar"] { background: #f4eadc; }
.hero {
    padding: 1.4rem 1.6rem; border-radius: 24px;
    background: linear-gradient(135deg,#fffaf2,#f4e4d0);
    border: 1px solid #ead7bf; margin-bottom: 1rem;
}
.hero h1 { color: var(--maroon); margin-bottom: .2rem; }
.card {
    padding: 1rem; border-radius: 18px; background: white;
    border: 1px solid #eadfce; box-shadow: 0 4px 18px rgba(70,40,20,.05);
}
.small { color:#6b625a; font-size:.9rem; }
</style>
""", unsafe_allow_html=True)

# ---------- Config & Sidebar Profile Switcher ----------
if "wedding_id" not in st.session_state:
    st.session_state.wedding_id = "default-wedding"

wd = wedding_date()
days_left = max((wd - date.today()).days, 0)
name = wedding_name()

st.sidebar.title("💍 Wedding Planner")
st.sidebar.caption(f"{wd.strftime('%d %B %Y')} • {days_left} days to go")

st.sidebar.markdown("---")
st.sidebar.subheader("💒 Profile Switcher")
selected_profile = st.sidebar.radio("View Side", ["Bride", "Groom", "Both (Shared)"], horizontal=False)
st.session_state.selected_side = selected_profile.lower().split()[0]  # 'bride', 'groom', or 'both'

st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["🏠 Home", "📅 Plan", "👥 People", "💰 Money", "📞 Vendors",
     "💍 Personal Prep", "🪔 Rituals", "🎪 Logistics", "📋 Info, Stays & Memories"]
)

if not is_configured():
    st.warning("Supabase is not configured yet. The app UI is available, but database operations are disabled. Follow README.md to configure it.")

def safe_count(table):
    try:
        return count_rows(table, st.session_state.wedding_id)
    except Exception:
        return 0

def filter_by_side(rows):
    """Helper to filter rows based on session profile state."""
    if not rows:
        return []
    side_mode = st.session_state.get("selected_side", "bride")
    if side_mode == "both":
        return rows
    
    filtered = []
    for r in rows:
        r_side = str(r.get("side", "")).lower()
        if not r_side or r_side == side_mode or r_side in ["common", "shared", "both"]:
            filtered.append(r)
    return filtered

# ---------- Home ----------
if page == "🏠 Home":
    st.markdown(f"""
    <div class="hero">
      <h1>💍 {name} ({selected_profile} View)</h1>
      <div class="small">Your wedding command center, organized for both sides.</div>
      <h2>{wd.strftime('%d %B %Y')} • ⏳ {days_left} days to go</h2>
    </div>
    """, unsafe_allow_html=True)

    # 1. High-Level Metrics Overview
    c1, c2, c3, c4 = st.columns(4)
    tasks_list = list_rows("tasks", st.session_state.wedding_id, limit=200)
    filtered_tasks = filter_by_side(tasks_list)
    completed_tasks = sum(1 for t in filtered_tasks if t.get("status") == "Done")
    total_tasks = len(filtered_tasks)
    
    guests_list = list_rows("guests", st.session_state.wedding_id, limit=500)
    filtered_guests = filter_by_side(guests_list)
    confirmed_rsvp = sum(1 for g in filtered_guests if str(g.get("rsvp","")).lower() == "yes")
    
    vendors_list = list_rows("vendors", st.session_state.wedding_id, limit=200)
    filtered_vendors = filter_by_side(vendors_list)
    
    funcs_list = list_rows("wedding_functions", st.session_state.wedding_id, limit=100)
    filtered_funcs = filter_by_side(funcs_list)

    c1.metric("📋 Task Progress", f"{completed_tasks} / {total_tasks}", delta=f"{int((completed_tasks/total_tasks)*100) if total_tasks > 0 else 0}% Done")
    c2.metric("👥 Confirmed Guests", f"{confirmed_rsvp} / {len(filtered_guests)}")
    c3.metric("📞 Booked Vendors", len(filtered_vendors))
    c4.metric("💒 Total Functions", len(filtered_funcs))

    st.markdown("---")

    # 2. Split Layout: Actionable Items & Today's Schedule/Roadmap
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.subheader("🚨 Priority Action Items")
        if filtered_tasks:
            # Filter out tasks that have no title to avoid empty cards
            valid_pending_tasks = [t for t in filtered_tasks if t.get("status") != "Done" and t.get("title")]
            
            if valid_pending_tasks:
                for t in valid_pending_tasks[:4]:
                    with st.container(border=True):
                        t_col1, t_col2 = st.columns([3, 1])
                        t_col1.markdown(f"**📌 {t.get('title')}**")
                        t_col1.caption(f"Due: {str(t.get('due_date','TBD'))[:10]} • Owner: {t.get('owner','N/A')}")
                        
                        # Quick status toggle directly on home page
                        if t_col2.button("✅ Done", key=f"home_done_{t.get('id')}"):
                            if is_configured():
                                update_row("tasks", t["id"], {"status": "Done"})
                                st.rerun()
            else:
                st.success("All tasks for this profile are completed! 🎉")
        else:
            st.info("No tasks logged yet. Head to Plan to add some.")

    with col_right:
        st.subheader("📍 Upcoming Functions Roadmap")
        if filtered_funcs:
            sorted_funcs = sorted([f for f in filtered_funcs if f.get("name") or f.get("function_event")], key=lambda x: str(x.get("event_date", "9999-12-31")))
            if sorted_funcs:
                for f in sorted_funcs[:3]:
                    with st.container(border=True):
                        st.markdown(f"**🪔 {f.get('name', f.get('function_event'))}**")
                        st.caption(f"📅 {str(f.get('event_date', f.get('planned_date', 'TBD')))[:10]} | 📍 {f.get('venue', f.get('location', 'TBD'))}")
            else:
                st.info("No active functions found.")
        else:
            st.info("No wedding functions scheduled yet.")
            
        st.markdown("### 💰 Budget Snapshot")
        budgets_list = filter_by_side(list_rows("budgets", st.session_state.wedding_id, limit=200))
        if budgets_list:
            df_b = pd.DataFrame(budgets_list)
            tot_p = float(df_b["planned"].fillna(0).sum()) if "planned" in df_b.columns else 0.0
            tot_a = float(df_b["actual"].fillna(0).sum()) if "actual" in df_b.columns else 0.0
            st.progress(min(tot_a / tot_p if tot_p > 0 else 0.0, 1.0), text=f"Spent ₹{tot_a:,.0f} of ₹{tot_p:,.0f} Planned")
        else:
            st.caption("No budget tracking data added yet.")
# ---------- Plan ----------
elif page == "📅 Plan":
    st.title(f"📅 Plan — {selected_profile} View")
    tab1, tab2 = st.tabs(["Wedding Functions", "Master Checklist"])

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
            
            if "budget_inr" in df_funcs.columns:
                total_func_budget = df_funcs['budget_inr'].fillna(0).sum()
                col3.metric("💰 Total Functions Budget", f"₹{total_func_budget:,.0f}")
            else:
                col3.metric("💰 Total Functions Budget", "₹0")
                
            st.markdown("---")
            
            view_mode = st.radio("Display Mode", ["📅 Interactive Timeline & Sequence", "👥 Side-by-Side Reassignment"], horizontal=True)
            
            if view_mode == "📅 Interactive Timeline & Sequence":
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
                                new_venue = st.text_input("Venue / Location", value=str(f.get('venue', f.get('location', ''))), key=f"venue_{f.get('id')}")
                            with det_col2:
                                new_notes = f.get('typical_maharashtrian_context', f.get('notes', ''))
                                new_guests = st.number_input("Estimated Guests", value=int(f.get('guests_est', 0) or 0), step=10, key=f"guests_{f.get('id')}")
                                new_budget = st.number_input("Allocated Budget (₹)", value=float(f.get('budget_inr', 0) or 0.0), step=5000.0, key=f"budget_{f.get('id')}")
                                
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
                            
            elif view_mode == "👥 Side-by-Side Reassignment":
                st.markdown("### ⚖️ Bride vs. Groom Side Allocation Dashboard (Chronological Order)")
                st.caption("Ceremonies under each side are automatically sorted by your sequence order.")
                b_col, g_col = st.columns(2)
                
                all_raw_funcs = list_rows("wedding_functions", st.session_state.wedding_id, limit=100)
                
                df_all = pd.DataFrame(all_raw_funcs)
                if not df_all.empty:
                    if "sort_order" not in df_all.columns:
                        df_all["sort_order"] = 0
                    else:
                        df_all["sort_order"] = pd.to_numeric(df_all["sort_order"], errors="coerce").fillna(0).astype(int)
                    df_all = df_all.sort_values(by="sort_order", ascending=True).to_dict(orient="records")
                else:
                    df_all = []
                
                with b_col:
                    st.markdown("#### 👰 Bride's Side Functions")
                    bride_funcs = [f for f in df_all if str(f.get("side","")).lower() == "bride"]
                    if bride_funcs:
                        for bf in bride_funcs:
                            with st.container(border=True):
                                seq_val = int(bf.get('sort_order', 0) or 0)
                                func_name = str(bf.get('name', bf.get('function_event', 'Function')))
                                is_kelvan_item = "kelvan" in func_name.lower()
                                
                                st.markdown(f"**💍 {func_name}** &nbsp; <span style='font-size:0.75rem; background:#ffe6d5; color:#994d00; padding:1px 6px; border-radius:8px;'>Seq: {seq_val}</span>", unsafe_allow_html=True)
                                
                                host_txt = ""
                                if is_kelvan_item and bf.get('notes'):
                                    host_txt = f" | 🍽️ Hosting Schedule: {bf.get('notes')}"
                                    st.caption(f"📍 Multiple Family Dinners{host_txt}")
                                else:
                                    st.caption(f"📅 {str(bf.get('event_date','TBD'))[:10]} | 📍 {bf.get('venue','TBD')}")
                                
                                sub_c1, sub_c2 = st.columns(2)
                                with sub_c1:
                                    if st.button("➡️ Groom Side", key=f"move_g_{bf.get('id')}"):
                                        if is_configured():
                                            update_row("wedding_functions", bf["id"], {"side": "groom"})
                                            st.rerun()
                                with sub_c2:
                                    if st.button("🗑️ Remove", key=f"del_b_{bf.get('id')}"):
                                        if is_configured():
                                            delete_row("wedding_functions", bf["id"])
                                            st.rerun()
                    else:
                        st.info("No bride-specific functions assigned.")
                        
                with g_col:
                    st.markdown("#### 👨 Groom's Side Functions")
                    groom_funcs = [f for f in df_all if str(f.get("side","")).lower() == "groom"]
                    if groom_funcs:
                        for gf in groom_funcs:
                            with st.container(border=True):
                                seq_val = int(gf.get('sort_order', 0) or 0)
                                func_name = str(gf.get('name', gf.get('function_event', 'Function')))
                                is_kelvan_item = "kelvan" in func_name.lower()
                                
                                st.markdown(f"**💍 {func_name}** &nbsp; <span style='font-size:0.75rem; background:#ffe6d5; color:#994d00; padding:1px 6px; border-radius:8px;'>Seq: {seq_val}</span>", unsafe_allow_html=True)
                                
                                host_txt = ""
                                if is_kelvan_item and gf.get('notes'):
                                    host_txt = f" | 🍽️ Hosting Schedule: {gf.get('notes')}"
                                    st.caption(f"📍 Multiple Family Dinners{host_txt}")
                                else:
                                    st.caption(f"📅 {str(gf.get('event_date','TBD'))[:10]} | 📍 {gf.get('venue','TBD')}")
                                
                                sub_c3, sub_c4 = st.columns(2)
                                with sub_c3:
                                    if st.button("⬅️ Bride Side", key=f"move_b_{gf.get('id')}"):
                                        if is_configured():
                                            update_row("wedding_functions", gf["id"], {"side": "bride"})
                                            st.rerun()
                                with sub_c4:
                                    if st.button("🗑️ Remove", key=f"del_g_{gf.get('id')}"):
                                        if is_configured():
                                            delete_row("wedding_functions", gf["id"])
                                            st.rerun()
                    else:
                        st.info("No groom-specific functions assigned.")
        else:
            st.info("No wedding functions added yet. Use the form below to create your first event!")

        st.markdown("---")
        with st.expander("➕ Add New Wedding Function"):
            with st.form("function_form"):
                a, b = st.columns(2)
                fname = a.text_input("Function Name", placeholder="e.g., Kelvan / Halad / Reception")
                fdate = b.date_input("Event Date", value=wd)
                
                c, d = st.columns(2)
                fvenue = c.text_input("Venue / Location Name")
                fnotes = d.text_input("Typical Maharashtrian Context", placeholder="e.g., Traditional pre-wedding family feast")
                
                if st.form_submit_button("✨ Add Ceremony to Roadmap"):
                    if is_configured() and fname:
                        current_side_val = st.session_state.get("selected_side", "bride")
                        insert_row("wedding_functions", {
                            "wedding_id": st.session_state.wedding_id,
                            "side": current_side_val if current_side_val != "both" else "common",
                            "name": fname, 
                            "event_date": fdate.isoformat(),
                            "venue": fvenue,
                            "notes": fnotes,
                            "sort_order": 0
                        })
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
            
            # Use text_input disabled=True so user cannot change the locked owner tag
            owner = z.text_input("Owner Tag", value=fixed_owner, disabled=True)
            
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
                        "owner": fixed_owner, 
                        "category": category, 
                        "status": "Not Started"
                    })
                    st.success("Task added successfully.")
                    st.rerun()

        tasks = filter_by_side(list_rows("tasks", st.session_state.wedding_id, limit=200))
        if tasks:
            for t in tasks:
                if t.get("title"):
                    with st.container(border=True):
                        c1, c2, c3, c4 = st.columns([3, 2, 1.5, 0.8])
                        c1.markdown(f"**📌 {t.get('title')}**")
                        c1.caption(f"Domain: {t.get('category','General')} • Owner: {t.get('owner','Unassigned')} • Side: {t.get('side','common').capitalize()}")
                        c2.write(f"Due: {str(t.get('due_date','TBD'))[:10]}")
                        
                        current_status = t.get("status") if t.get("status") in ["Not Started", "In Progress", "Done"] else "Not Started"
                        status_options = ["Not Started", "In Progress", "Done"]
                        new_status = c3.selectbox("Status", status_options, index=status_options.index(current_status), key=f"status_{t.get('id')}")
                        if new_status != t.get("status") and is_configured():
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
# # ---------- People ----------
# elif page == "👥 People":
#     st.title(f"👥 People, Guest List & Room Manager — {selected_profile} View")
    
#     tab1, tab2, tab3, tab4 = st.tabs([
#         "📊 Tabular Guest Directory", 
#         "🏨 Room Allocations & CRUD", 
#         "➕ Add Single Guest", 
#         "📥 Bulk Import Guests"
#     ])
    
#     # 1. Fetch raw data reliably from Supabase
#     raw_guests = list_rows("guests", st.session_state.wedding_id, limit=1000)

#     if raw_guests:
#         df_guests = pd.DataFrame(raw_guests)
#     else:
#         df_guests = pd.DataFrame()

#     # 2. Resilient Schema Mapping & Fallback so columns always exist in memory even if missing in DB
#     required_columns = {
#         "id": None,
#         "name": "Unnamed Guest",
#         "side": "common",
#         "group_category": "General",
#         "guests_count": 1,
#         "rsvp_status": "Pending",
#         "table_allocation": "Unassigned",
#         "phone": ""
#     }

#     for col, default_val in required_columns.items():
#         if col not in df_guests.columns:
#             df_guests[col] = default_val

#     # Ensure correct data types
#     df_guests["guests_count"] = pd.to_numeric(df_guests["guests_count"], errors="coerce").fillna(1).astype(int)
#     df_guests["name"] = df_guests["name"].astype(str)

#     # Filter by profile side if applicable
#     if "side" in df_guests.columns and selected_profile.lower() in ["bride", "groom"]:
#         viewable_guests = df_guests[
#             (df_guests["side"].astype(str).str.lower() == selected_profile.lower()) | 
#             (df_guests["side"].astype(str).str.lower() == "common") |
#             (df_guests["side"].astype(str).str.lower() == "nan")
#         ]
#     else:
#         viewable_guests = df_guests

#     # Helper function for safe payload insertion (strictly filters to columns that exist in the DB schema)
#     def safe_guest_payload(raw_data):
#         payload = {
#             "wedding_id": raw_data.get("wedding_id"),
#             "name": raw_data.get("name")
#         }
#         optional_keys = ["side", "phone", "table_allocation", "guests_count", "rsvp_status", "group_category"]
#         for k in optional_keys:
#             if k in raw_data and raw_data[k] is not None and str(raw_data[k]).lower() != "nan":
#                 if k in df_guests.columns:
#                     payload[k] = raw_data[k]
#         return payload

#     # Hindi Translation mapping dictionary for keys/values
#     hi_translations = {
#         "Comprehensive Tabular Guest Directory": "व्यापक अतिथि सूची निर्देशिका",
#         "Review, filter, and manage your complete guest roster.": "अपनी पूरी अतिथि सूची की समीक्षा करें, फ़िल्टर करें और प्रबंधित करें।",
#         "Search Guest Name": "अतिथि का नाम खोजें",
#         "Filter Side": "पक्ष फ़िल्टर करें",
#         "Filter Group": "समूह फ़िल्टर करें",
#         "Filter RSVP": "आरएसवीपी फ़िल्टर करें",
#         "Total Displayed Records": "कुल प्रदर्शित रिकॉर्ड",
#         "Total Headcount": "कुल अतिथियों की संख्या",
#         "Confirmed RSVPs": "पुष्टि किए गए आरएसवीपी",
#         "Dedicated Room Allocations & Stay Manager": "समर्पित कमरा आवंटन और प्रवास प्रबंधक",
#         "Manage hotel rooms, assign lodging blocks, and organize guest stays.": "होटल के कमरे प्रबंधित करें, ठहरने के ब्लॉक आवंटित करें और अतिथि प्रवास व्यवस्थित करें।",
#         "Guests Lodged": "ठहरे हुए अतिथि",
#         "Awaiting Room Assignment": "कमरा आवंटन की प्रतीक्षा है",
#         "Unique Rooms / Blocks": "अद्वितीय कमरे / ब्लॉक",
#         "Add Single Guest": "एकल अतिथि जोड़ें",
#         "Guest Name / Family Head *": "अतिथि का नाम / परिवार प्रमुख *",
#         "Side": "पक्ष",
#         "Group / Category": "समूह / श्रेणी",
#         "Total Headcount in Party": "पार्टी में कुल संख्या",
#         "RSVP Status": "आरएसवीपी स्थिति",
#         "Phone Number": "फ़ोन नंबर",
#         "Table Seating Allocation": "टेबल बैठने का आवंटन",
#         "Save Guest to Database": "डेटाबेस में अतिथि सहेजें",
#         "Bulk Import Guest List via Excel / CSV": "एक्सेल / सीएसवी के माध्यम से थोक आयात अतिथि सूची",
#         "Confirm & Import All Guests": "पुष्टि करें और सभी अतिथियों को आयात करें"
#     }

#     def t(text):
#         if st.session_state.get("lang_mode", "English") == "Hindi (हिंदी)":
#             return hi_translations.get(text, text)
#         return text


#     # --- TAB 1: Tabular Guest Directory ---
#     with tab1:
#         lang_col1, lang_col2 = st.columns([4, 1])
#         with lang_col1:
#             st.markdown(f"### 📊 {t('Comprehensive Tabular Guest Directory')}")
#             st.caption(t("Review, filter, and manage your complete guest roster."))
#         with lang_col2:
#             lang_mode = st.selectbox("🌐 Language", ["English", "Hindi (हिंदी)"], key="lang_mode_selector")
        
#         if not df_guests.empty:
#             fc1, fc2, fc3, fc4 = st.columns(4)
#             with fc1:
#                 search_query = st.text_input(f"🔍 {t('Search Guest Name')}", placeholder="Type name...", key="dir_search_v3")
#             with fc2:
#                 side_filter = st.selectbox(f"📁 {t('Filter Side')}", ["All", "Bride", "Groom", "Common"], key="dir_side_v3")
#             with fc3:
#                 available_groups = ["All"] + list(df_guests["group_category"].dropna().unique())
#                 group_filter = st.selectbox(f"🏷️ {t('Filter Group')}", available_groups, key="dir_group_v3")
#             with fc4:
#                 rsvp_filter = st.selectbox(f"📋 {t('Filter RSVP')}", ["All", "Pending", "Confirmed", "Declined"], key="dir_rsvp_v3")
            
#             grid_df = viewable_guests.copy()
#             if search_query:
#                 grid_df = grid_df[grid_df["name"].str.contains(search_query, case=False, na=False)]
#             if side_filter != "All":
#                 grid_df = grid_df[grid_df["side"].astype(str).str.lower() == side_filter.lower()]
#             if group_filter != "All":
#                 grid_df = grid_df[grid_df["group_category"] == group_filter]
#             if rsvp_filter != "All":
#                 grid_df = grid_df[grid_df["rsvp_status"].astype(str).str.lower() == rsvp_filter.lower()]
            
#             mc1, mc2, mc3 = st.columns(3)
#             mc1.metric(f"👥 {t('Total Displayed Records')}", len(grid_df))
#             mc2.metric(f"🎟️ {t('Total Headcount')}", int(grid_df["guests_count"].sum()) if not grid_df.empty else 0)
#             mc3.metric(f"✅ {t('Confirmed RSVPs')}", len(grid_df[grid_df["rsvp_status"].astype(str).str.lower() == "confirmed"]))
            
#             st.markdown("---")
            
#             display_cols = ["name", "side", "group_category", "guests_count", "rsvp_status", "table_allocation", "phone"]
#             valid_display_cols = [c for c in display_cols if c in grid_df.columns]
            
#             # Enhanced Table view with increased font styling via custom HTML/CSS wrapper
#             st.markdown("""
#                 <style>
#                 table {
#                     font-size: 16px !important;
#                 }
#                 th {
#                     font-size: 17px !important;
#                     font-weight: bold !important;
#                 }
#                 td {
#                     font-size: 16px !important;
#                 }
#                 </style>
#             """, unsafe_allow_html=True)

#             # Interactive multi-selection deletion workflow
#             st.markdown("#### 🗑️ Select Guests for Bulk Deletion")
#             if not grid_df.empty:
#                 grid_df_selectable = grid_df.copy()
#                 grid_df_selectable.insert(0, "Select", False)
                
#                 edited_df = st.data_editor(
#                     grid_df_selectable[ ["Select"] + valid_display_cols ],
#                     use_container_width=True,
#                     hide_index=True,
#                     key="guest_multi_delete_editor"
#                 )
                
#                 selected_rows_to_delete = edited_df[edited_df["Select"] == True]
                
#                 dc1, dc2 = st.columns([3, 1])
#                 with dc1:
#                     st.write(f"Selected **{len(selected_rows_to_delete)}** guest(s) for removal.")
#                 with dc2:
#                     if st.button("🗑️ Delete Selected Guests", type="primary", key="execute_multi_delete_btn"):
#                         if len(selected_rows_to_delete) > 0 and is_configured():
#                             deleted_count = 0
#                             for _, sel_row in selected_rows_to_delete.iterrows():
#                                 guest_nm = sel_row["name"]
#                                 target_match = grid_df[grid_df["name"] == guest_nm]
#                                 if not target_match.empty:
#                                     target_row = target_match.iloc[0]
#                                     if "id" in target_row and pd.notna(target_row["id"]):
#                                         delete_row("guests", target_row["id"])
#                                         if "session_rooms" in st.session_state and guest_nm in st.session_state.session_rooms:
#                                             del st.session_state.session_rooms[guest_nm]
#                                         deleted_count += 1
#                             st.success(f"Successfully deleted {deleted_count} guest(s)!")
#                             st.rerun()
#                         else:
#                             st.warning("Please select at least one guest checkbox to delete.")
#         else:
#             st.warning("⚠️ No guest records found in the database. Please add a guest using the 'Add Single Guest' or 'Bulk Import' tab.")

#     # --- TAB 2: Room Allocations & CRUD ---
#     with tab2:
#         st.markdown(f"### 🏨 {t('Dedicated Room Allocations & Stay Manager')}")
#         st.caption(t("Manage hotel rooms, assign lodging blocks, and organize guest stays."))
        
#         if "session_rooms" not in st.session_state:
#             st.session_state.session_rooms = {}
#         if "hotel_floorplan" not in st.session_state:
#             st.session_state.hotel_floorplan = None

#         df_guests["room_allocation"] = df_guests["name"].map(lambda x: st.session_state.session_rooms.get(x, "Unassigned"))

#         assigned_room_df = df_guests[~df_guests["room_allocation"].astype(str).str.lower().isin(["unassigned", "", "nan", "none"])]
#         unassigned_room_df = df_guests[df_guests["room_allocation"].astype(str).str.lower().isin(["unassigned", "", "nan", "none"])]
        
#         rc1, rc2, rc3 = st.columns(3)
#         rc1.metric(f"🏨 {t('Guests Lodged')}", len(assigned_room_df))
#         rc2.metric(f"🧳 {t('Awaiting Room Assignment')}", len(unassigned_room_df))
#         rc3.metric(f"🚪 {t('Unique Rooms / Blocks')}", len(assigned_room_df["room_allocation"].dropna().unique()))
        
#         st.markdown("---")
#         st.markdown("#### 🛠️ Room Allocation & Floor Plan Control Panel")
        
#         crud_action = st.radio("Choose Room Operation", ["assign_room", "bulk_reassign_room", "clear_room", "floorplan_manager"], horizontal=True, format_func=lambda x: {
#             "assign_room": "➕ Assign / Search Guest Room",
#             "bulk_reassign_room": "📦 Move Entire Block",
#             "clear_room": "🧹 Unassign Room",
#             "floorplan_manager": "🗺️ Floor Plan & Visual Tiles"
#         }[x])
        
#         if crud_action == "assign_room":
#             with st.form("single_room_crud_form"):
#                 sc1, sc2, sc3 = st.columns(3)
#                 guest_search_query = sc1.text_input("🔍 Filter / Search Guest or Family", placeholder="Type name to filter...")
                
#                 filtered_guest_list = list(df_guests["name"].dropna().unique())
#                 if guest_search_query:
#                     filtered_guest_list = [g for g in filtered_guest_list if guest_search_query.lower() in g.lower()]
                
#                 target_guest_name = sc1.selectbox("Select Filtered Guest / Family", filtered_guest_list if filtered_guest_list else ["No matches found"])
#                 current_room = st.session_state.session_rooms.get(target_guest_name, "Unassigned")
#                 new_room_no = sc2.text_input("Room Number / Hotel Block", value=str(current_room) if str(current_room).lower() not in ["unassigned", "nan"] else "")
#                 sc3.write("")
#                 sc3.write("")
#                 submit_room_update = st.form_submit_button("💾 Save Room Assignment")
                
#                 if submit_room_update and target_guest_name != "No matches found" and target_guest_name:
#                     st.session_state.session_rooms[target_guest_name] = new_room_no if new_room_no else "Unassigned"
#                     st.success(f"Assigned room '{new_room_no}' to {target_guest_name}!")
#                     st.rerun()
                            
#         elif crud_action == "bulk_reassign_room":
#             with st.form("bulk_room_crud_form"):
#                 bc1, bc2, bc3 = st.columns(3)
#                 existing_rooms = [r for r in df_guests["room_allocation"].dropna().unique() if str(r).lower() not in ["unassigned", "nan", ""]]
#                 source_room = bc1.selectbox("Select Existing Room to Move", existing_rooms if existing_rooms else ["None available"])
#                 destination_room = bc2.text_input("New Room Number / Block")
#                 bc3.write("")
#                 bc3.write("")
#                 submit_bulk_room = st.form_submit_button("🔄 Move Room Occupants")
                
#                 if submit_bulk_room and source_room != "None available" and destination_room:
#                     count_moved = 0
#                     for gname, rval in st.session_state.session_rooms.items():
#                         if str(rval) == str(source_room):
#                             st.session_state.session_rooms[gname] = destination_room
#                             count_moved += 1
#                     st.success(f"Successfully moved {count_moved} occupants from Room {source_room} to Room {destination_room}!")
#                     st.rerun()
                        
#         elif crud_action == "clear_room":
#             with st.form("clear_room_form"):
#                 cc1, cc2 = st.columns([3, 1])
#                 guest_to_clear = cc1.selectbox("Select Guest to Remove from Room", list(df_guests["name"].dropna().unique()))
#                 cc2.write("")
#                 cc2.write("")
#                 submit_clear = st.form_submit_button("🧹 Clear Room Assignment")
                
#                 if submit_clear and guest_to_clear:
#                     st.session_state.session_rooms[guest_to_clear] = "Unassigned"
#                     st.success(f"Cleared room for {guest_to_clear}!")
#                     st.rerun()

#         elif crud_action == "floorplan_manager":
#             st.markdown("#### 🗺️ Hotel Floor Plan Layout & Visual Block Tiles")
#             uploaded_floorplan = st.file_uploader("Upload Hotel Floor Plan Image (.png, .jpg, .jpeg)", type=["png", "jpg", "jpeg"], key="hotel_floorplan_uploader")
#             if uploaded_floorplan is not None:
#                 st.session_state.hotel_floorplan = uploaded_floorplan
#                 st.success("Floor plan uploaded successfully!")
            
#             if st.session_state.get("hotel_floorplan") is not None:
#                 st.image(st.session_state.hotel_floorplan, caption="Uploaded Hotel Floor Plan", use_container_width=True)
            
#             st.markdown("---")
#             st.markdown("#### 🪟 Allocated Family Name Tiles")
#             all_rooms = sorted(df_guests["room_allocation"].fillna("Unassigned").unique(), key=str)
            
#             # Display responsive card/tile grid layout
#             tile_cols = st.columns(3)
#             for idx, rm in enumerate(all_rooms):
#                 room_title = str(rm) if rm and str(rm).lower() not in ["nan", "none", ""] else "Unassigned / No Room"
#                 occupants = df_guests[df_guests["room_allocation"].fillna("Unassigned") == rm]
                
#                 with tile_cols[idx % 3]:
#                     st.markdown(f"""
#                         <div style="padding: 15px; border-radius: 10px; border: 2px solid #ff4b4b; background-color: #fafafa; margin-bottom: 15px;">
#                             <h4 style="margin: 0; color: #ff4b4b;">🚪 Room / Block: {room_title}</h4>
#                             <p style="margin: 5px 0; font-size: 14px; font-weight: bold; color: #333;">Total Heads: {int(occupants['guests_count'].sum())}</p>
#                             <hr style="margin: 5px 0;">
#                             <p style="margin: 0; font-size: 15px;"><b>Families / Guests:</b><br>{'<br>'.join([f"• {n}" for n in occupants['name'].tolist()])}</p>
#                         </div>
#                     """, unsafe_allow_html=True)

#         st.markdown("---")
#         st.markdown("#### 🚪 Room Occupancy Lists")
#         all_rooms_list = sorted(df_guests["room_allocation"].fillna("Unassigned").unique(), key=str)
#         for rm in all_rooms_list:
#             room_title = str(rm) if rm and str(rm).lower() not in ["nan", "none", ""] else "Unassigned / No Room"
#             occupants = df_guests[df_guests["room_allocation"].fillna("Unassigned") == rm]
            
#             with st.expander(f"Block / Room: {room_title} ({len(occupants)} Party / {occupants['guests_count'].sum()} Heads)"):
#                 st.dataframe(
#                     occupants[["name", "side", "group_category", "guests_count", "phone", "table_allocation"]],
#                     use_container_width=True,
#                     hide_index=True
#                 )

#     # --- TAB 3: Add Single Guest ---
#     with tab3:
#         st.markdown(f"### ➕ {t('Add Single Guest')}")
#         current_side_val = st.session_state.get("selected_side", "bride")
#         default_side = current_side_val if current_side_val in ["bride", "groom"] else "common"
        
#         with st.form("single_guest_form_final", clear_on_submit=True):
#             g_col1, g_col2 = st.columns(2)
#             name = g_col1.text_input(t("Guest Name / Family Head *"))
#             side = g_col2.selectbox(t("Side"), ["bride", "groom", "common"], index=["bride", "groom", "common"].index(default_side) if default_side in ["bride", "groom", "common"] else 2)
            
#             g_col3, g_col4 = st.columns(2)
#             group_category = g_col3.text_input(t("Group / Category"), value="Family", placeholder="e.g., Family, Friends, Relatives")
#             guests_count = g_col4.number_input(t("Total Headcount in Party"), value=1, min_value=1, step=1)
            
#             g_col5, g_col6 = st.columns(2)
#             rsvp_status = g_col5.selectbox(t("RSVP Status"), ["Pending", "Confirmed", "Declined"])
#             phone = g_col6.text_input(t("Phone Number"), placeholder="+919876543210")
            
#             g_col7, _ = st.columns(2)
#             table_allocation = g_col7.text_input(t("Table Seating Allocation"), placeholder="e.g., Table 1, VIP Table")
            
#             submitted = st.form_submit_button(t("Save Guest to Database"))
#             if submitted:
#                 if is_configured() and name:
#                     cleaned_name = name.strip()
#                     existing_names = [str(n).strip().lower() for n in df_guests["name"].dropna().unique()] if not df_guests.empty else []
                    
#                     if cleaned_name.lower() in existing_names:
#                         st.error(f"❌ A guest with the name '{cleaned_name}' already exists in your guest list! Please use a unique name or family identifier.")
#                     else:
#                         raw_payload = {
#                             "wedding_id": st.session_state.wedding_id,
#                             "name": cleaned_name,
#                             "side": side,
#                             "group_category": group_category,
#                             "guests_count": int(guests_count),
#                             "rsvp_status": rsvp_status,
#                             "table_allocation": table_allocation,
#                             "phone": phone
#                         }
                        
#                         try:
#                             insert_row("guests", safe_guest_payload(raw_payload))
#                             st.success(f"Successfully saved {cleaned_name} to Supabase!")
#                             st.rerun()
#                         except Exception as err:
#                             try:
#                                 basic_payload = {
#                                     "wedding_id": st.session_state.wedding_id,
#                                     "name": cleaned_name,
#                                     "side": side,
#                                     "phone": phone
#                                 }
#                                 insert_row("guests", basic_payload)
#                                 st.success(f"Successfully saved {cleaned_name} (basic fields) to Supabase!")
#                                 st.rerun()
#                             except Exception as inner_err:
#                                 st.error(f"Database error inserting guest: {inner_err}")
#                 elif not name:
#                     st.error("Please enter a guest name.")

#     # --- TAB 4: Bulk Import Guests ---
#     with tab4:
#         st.markdown(f"### 📊 {t('Bulk Import Guest List via Excel / CSV')}")
#         st.markdown("""
#         Upload your spreadsheet to instantly import your entire guest list. 
#         Make sure your file includes columns like `name`, `side`, `group_category`, `guests_count`, `rsvp_status`, `table_allocation`, and `phone`.
#         """)
        
#         sample_data = pd.DataFrame([
#             {
#                 "name": "Mr. & Mrs. Kulkarni",
#                 "side": selected_profile.lower() if selected_profile.lower() in ["bride", "groom"] else "common",
#                 "group_category": "Family",
#                 "guests_count": 2,
#                 "rsvp_status": "Pending",
#                 "table_allocation": "Table 1",
#                 "phone": "+919876543210"
#             }
#         ])
        
#         csv_template = sample_data.to_csv(index=False).encode('utf-8')
#         st.download_button(
#             label="📥 Download Sample CSV Template",
#             data=csv_template,
#             file_name="wedding_guest_list_template.csv",
#             mime="text/csv"
#         )
        
#         st.markdown("---")
#         uploaded_file = st.file_uploader("Upload Excel (.xlsx) or CSV File", type=["csv", "xlsx"], key="bulk_guest_uploader_v3")
        
#         if uploaded_file is not None:
#             try:
#                 if uploaded_file.name.endswith('.csv'):
#                     df_upload = pd.read_csv(uploaded_file)
#                 else:
#                     df_upload = pd.read_excel(uploaded_file)
                
#                 st.success(f"Successfully loaded file with {len(df_upload)} rows!")
#                 st.dataframe(df_upload.head(), use_container_width=True)
                
#                 if st.button(t("Confirm & Import All Guests"), key="confirm_bulk_import_btn_v3"):
#                     if is_configured():
#                         imported_count = 0
#                         skipped_count = 0
#                         existing_names = [str(n).strip().lower() for n in df_guests["name"].dropna().unique()] if not df_guests.empty else []
                        
#                         for _, row in df_upload.iterrows():
#                             guest_name = str(row.get("name", "")).strip()
#                             if guest_name and guest_name.lower() != "nan":
#                                 if guest_name.lower() in existing_names:
#                                     skipped_count += 1
#                                     continue # Skip duplicates automatically
                                    
#                                 row_side = str(row.get("side", selected_profile.lower())).strip().lower()
#                                 if row_side not in ["bride", "groom", "common"]:
#                                     row_side = "common"
                                    
#                                 # Build exact raw dict matching the Supabase column requirements directly
#                                 direct_payload = {
#                                     "wedding_id": st.session_state.wedding_id,
#                                     "name": guest_name,
#                                     "side": row_side,
#                                     "group_category": str(row.get("group_category", "General")),
#                                     "guests_count": int(row.get("guests_count", 1) or 1) if pd.notna(row.get("guests_count")) else 1,
#                                     "rsvp_status": str(row.get("rsvp_status", "Pending")),
#                                     "table_allocation": str(row.get("table_allocation", "")),
#                                     "phone": str(row.get("phone", ""))
#                                 }
                                
#                                 try:
#                                     # Directly insert the payload into the Supabase table via standard API call
#                                     insert_row("guests", direct_payload)
#                                     existing_names.append(guest_name.lower())
#                                     imported_count += 1
#                                 except Exception as bulk_err:
#                                     try:
#                                         # Minimal fallback payload if extra columns fail strict table checks
#                                         basic_row = {
#                                             "wedding_id": st.session_state.wedding_id,
#                                             "name": guest_name,
#                                             "side": row_side,
#                                             "phone": str(row.get("phone", ""))
#                                         }
#                                         insert_row("guests", basic_row)
#                                         existing_names.append(guest_name.lower())
#                                         imported_count += 1
#                                     except Exception as inner_fallback_err:
#                                         st.error(f"Failed to insert row '{guest_name}': {inner_fallback_err}")
                                    
#                         st.success(f"Successfully inserted {imported_count} new guests into your database! (Skipped {skipped_count} duplicate names)")
#                         st.rerun()
#             except Exception as e:
#                 st.error(f"Error processing import file: {e}")

# ---------- People ----------
elif page == "👥 People":
    st.title(f"👥 People, Guest List & Room Manager — {selected_profile} View")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Guest Directory", 
        "🏨 Room Allocations", 
        "⚡ Quick Add",
        "📋 Paste WhatsApp List",
        "🎙️ Voice Dictation (For Parents)"
    ])
    
    # 1. Fetch raw data reliably from Supabase
    raw_guests = list_rows("guests", st.session_state.wedding_id, limit=1000)
    df_guests = pd.DataFrame(raw_guests) if raw_guests else pd.DataFrame()

    # 2. Resilient Schema Fallbacks
    required_columns = {
        "id": None,
        "name": "Unnamed Guest",
        "side": "common",
        "city": "",
        "phone": ""
    }

    for col, default_val in required_columns.items():
        if col not in df_guests.columns:
            df_guests[col] = default_val

    df_guests["name"] = df_guests["name"].astype(str)

    # Filter by profile side if applicable
    if "side" in df_guests.columns and selected_profile.lower() in ["bride", "groom"]:
        viewable_guests = df_guests[
            (df_guests["side"].astype(str).str.lower() == selected_profile.lower()) | 
            (df_guests["side"].astype(str).str.lower() == "common") |
            (df_guests["side"].astype(str).str.lower() == "nan")
        ]
    else:
        viewable_guests = df_guests

    # --- TAB 1: Guest Directory & Deletion ---
    with tab1:
        st.markdown("### 📊 Guest Directory")
        st.caption("Review, filter, and manage your complete guest roster.")
        
        if not df_guests.empty:
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                search_query = st.text_input("🔍 Search Guest Name", placeholder="Type name...")
            with fc2:
                side_filter = st.selectbox("📁 Filter Side", ["All", "Bride", "Groom", "Common"])
            with fc3:
                city_filter = st.selectbox("🏙️ Filter City", ["All"] + sorted([str(c) for c in viewable_guests["city"].dropna().unique() if str(c).strip()]))
            
            grid_df = viewable_guests.copy()
            if search_query:
                grid_df = grid_df[grid_df["name"].str.contains(search_query, case=False, na=False)]
            if side_filter != "All":
                grid_df = grid_df[grid_df["side"].astype(str).str.lower() == side_filter.lower()]
            if city_filter != "All":
                grid_df = grid_df[grid_df["city"].astype(str).str.lower() == city_filter.lower()]
            
            st.metric("👥 Total Guests Added", len(grid_df))
            
            st.markdown("---")
            
            display_cols = ["name", "side", "city", "phone"]
            valid_display_cols = [c for c in display_cols if c in grid_df.columns]
            
            if not grid_df.empty:
                grid_df_selectable = grid_df.copy()
                grid_df_selectable.insert(0, "Select", False)
                
                edited_df = st.data_editor(
                    grid_df_selectable[["Select"] + valid_display_cols],
                    use_container_width=True,
                    hide_index=True,
                    key="guest_delete_editor"
                )
                
                selected_rows_to_delete = edited_df[edited_df["Select"] == True]
                
                if len(selected_rows_to_delete) > 0:
                    if st.button("🗑️ Delete Selected Guests", type="primary"):
                        if is_configured():
                            for _, sel_row in selected_rows_to_delete.iterrows():
                                target_match = grid_df[grid_df["name"] == sel_row["name"]]
                                if not target_match.empty:
                                    target_row = target_match.iloc[0]
                                    if "id" in target_row and pd.notna(target_row["id"]):
                                        delete_row("guests", target_row["id"])
                            st.success("Successfully deleted selected guest(s)!")
                            st.rerun()
        else:
            st.warning("⚠️ No guest records found in the database. Use Quick Add or Voice Dictation to start!")

    # --- TAB 2: Room Allocations ---
    with tab2:
        st.markdown("### 🏨 Room Allocations & Stay Manager")
        st.caption("Assign lodging blocks and manage guest stays.")
        
        if "session_rooms" not in st.session_state:
            st.session_state.session_rooms = {}

        df_guests["room_allocation"] = df_guests["name"].map(lambda x: st.session_state.session_rooms.get(x, "Unassigned"))

        with st.form("single_room_form"):
            sc1, sc2 = st.columns(2)
            target_guest_name = sc1.selectbox("Select Guest / Family", list(df_guests["name"].dropna().unique()) if not df_guests.empty else ["No guests available"])
            current_room = st.session_state.session_rooms.get(target_guest_name, "Unassigned")
            new_room_no = sc2.text_input("Room Number / Hotel Block", value=str(current_room) if str(current_room).lower() not in ["unassigned", "nan"] else "")
            
            submit_room_update = st.form_submit_button("💾 Save Room Assignment")
            
            if submit_room_update and target_guest_name != "No guests available":
                st.session_state.session_rooms[target_guest_name] = new_room_no if new_room_no else "Unassigned"
                st.success(f"Assigned room '{new_room_no}' to {target_guest_name}!")
                st.rerun()

    # --- TAB 3: Quick Add ---
    with tab3:
        st.markdown("### ⚡ Continuous Quick Add")
        st.caption("Type a guest name and hit save. The form stays ready for the next person.")

        if "last_added_guest" not in st.session_state:
            st.session_state.last_added_guest = ""

        with st.form("continuous_guest_form", clear_on_submit=True):
            g_col1, g_col2 = st.columns(2)
            quick_name = g_col1.text_input("Guest Name / Family Name *", placeholder="e.g. Ramesh Sharma")
            quick_side = g_col2.selectbox("Whose Side?", ["common", "bride", "groom"])
            
            g_col3, g_col4 = st.columns(2)
            quick_city = g_col3.text_input("City (Optional)", placeholder="e.g. Mumbai")
            quick_phone = g_col4.text_input("Phone (Optional)", placeholder="9876543210")
            
            add_another = st.form_submit_button("➕ Save & Add Next Guest", type="primary", use_container_width=True)
            
            if add_another:
                if is_configured() and quick_name:
                    cleaned_name = quick_name.strip()
                    payload = {
                        "wedding_id": st.session_state.wedding_id,
                        "name": cleaned_name,
                        "side": quick_side,
                        "city": quick_city.strip(),
                        "phone": quick_phone.strip()
                    }
                    try:
                        insert_row("guests", payload)
                        st.session_state.last_added_guest = cleaned_name
                        st.rerun()
                    except Exception as err:
                        st.error(f"Database error: {err}")
                elif not quick_name:
                    st.error("Please enter a guest name.")

        if st.session_state.last_added_guest:
            st.success(f"✅ Successfully added: **{st.session_state.last_added_guest}**!")

    # --- TAB 4: Paste WhatsApp List ---
    with tab4:
        st.markdown("### 📋 Paste WhatsApp Names Line-by-Line")
        st.info("💡 Copy a list of names from WhatsApp and paste them below (one name per line).")
        
        raw_whatsapp_text = st.text_area(
            "Paste names here:", 
            height=220, 
            placeholder="Ramesh Sharma\nSunita Gupta\nVikram Singh"
        )
        bulk_side = st.selectbox("Assign all to side:", ["common", "bride", "groom"], key="whatsapp_side_select")
        
        if st.button("🚀 Import All Lines Instantly", type="primary", use_container_width=True):
            if is_configured() and raw_whatsapp_text.strip():
                lines = raw_whatsapp_text.strip().split("\n")
                success_count = 0
                for line in lines:
                    clean_line = line.strip()
                    if clean_line:
                        payload = {
                            "wedding_id": st.session_state.wedding_id,
                            "name": clean_line,
                            "side": bulk_side,
                            "city": "",
                            "phone": ""
                        }
                        try:
                            insert_row("guests", payload)
                            success_count += 1
                        except Exception:
                            pass
                st.success(f"🎉 Successfully imported {success_count} guests!")
                st.rerun()
            else:
                st.warning("Please paste or type at least one name.")

    # --- TAB 5: Voice Dictation & Smart Parser ---
    with tab5:
        st.markdown("### 🎙️ Voice & Smart Dictation")
        st.info("🗣️ **How to use:** Tap the microphone icon on your phone's keyboard (Gboard/Apple Dictation) inside the box below, speak out the details naturally, and click save!")

        voice_side = st.selectbox("Default Side for Voice Entries:", ["common", "bride", "groom"], key="voice_side_sel")
        spoken_input = st.text_area(
            "Spoken / Dictated Text:", 
            height=150, 
            placeholder="Tap keyboard mic and say something like: 'Ramesh Sharma from Delhi phone 9876543210'"
        )

        if st.button("🎙️ Process & Save Spoken Guest", type="primary", use_container_width=True):
            if is_configured() and spoken_input.strip():
                text = spoken_input.strip()
                # Basic smart extraction helper for parents speaking naturally
                name = text.split("from")[0].split("phone")[0].split("-")[0].strip()
                
                city = ""
                if "from" in text.lower():
                    try:
                        city_part = text.lower().split("from")[1].split("phone")[0].strip()
                        city = city_part.title()
                    except Exception:
                        pass
                
                phone = ""
                if "phone" in text.lower():
                    try:
                        phone_part = text.lower().split("phone")[1].strip().split()[0]
                        phone = phone_part
                    except Exception:
                        pass

                payload = {
                    "wedding_id": st.session_state.wedding_id,
                    "name": name if name else text,
                    "side": voice_side,
                    "city": city,
                    "phone": phone
                }
                try:
                    insert_row("guests", payload)
                    st.success(f"🎙️ Successfully recognized and saved: **{payload['name']}** (City: {city or 'N/A'}, Phone: {phone or 'N/A'})!")
                    st.rerun()
                except Exception as err:
                    st.error(f"Error saving: {err}")
            else:
                st.warning("Please dictate or type guest details first.")
# ---------- Money ----------
elif page == "💰 Money":
    st.title(f"💰 Money & Vendor Payouts — {selected_profile} View")
    
    money_tab1, money_tab2 = st.tabs(["📊 Budget Ledger", "💳 Payments & Dues & History"])
    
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
# ---------- Vendors ----------
elif page == "📞 Vendors":
    st.title(f"📞 Vendors Directory & Contact Sharing — {selected_profile} View")
    
    vendor_tab1, vendor_tab2 = st.tabs(["📋 Vendors Directory & Management", "📱 Share Vendor Contact & vCard QR"])
    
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

# ---------- Personal Prep ----------
elif page == "💍 Personal Prep":
    st.title("💍 Personal Preparation & Trackers")
    
    current_side_val = st.session_state.get("selected_side", "both")
    
    # Conditionally build tabs based on selected side filter
    if current_side_val == "bride":
        tab_list = ["👰 Bride", "💎 Jewellery", "💆 Grooming"]
    elif current_side_val == "groom":
        tab_list = ["👨 Groom", "💎 Jewellery", "💆 Grooming"]
    else:
        tab_list = ["👨 Groom", "👰 Bride", "💎 Jewellery", "💆 Grooming"]
        
    tabs = st.tabs(tab_list)
    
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
    st.title(f"🪔 Rituals & Guruji — {selected_profile} View")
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

                with st.expander(f"🕉️ {g_name} ({g_fee})", expanded=False):
                    with st.form(key=f"edit_guruji_form_{g_id}"):
                        eg_guru = st.text_input("Guruji Name", value=g_name, key=f"eg_guru_{g_id}")
                        eg_phone = st.text_input("Phone Number", value=g_phone, key=f"eg_phone_{g_id}")
                        eg_fee_str = st.text_input("Dakshina / Fee", value=g_fee, key=f"eg_fee_{g_id}")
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
    st.title(f"🎪 Logistics & Venue Management — {selected_profile} View")
    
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
                "Est. Cost": parsed_cost,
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
    st.title(f"📋 Info, Stays & Memories — {selected_profile} View")
    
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

# # ---------- Settings ----------
# elif page == "⚙️ Settings":
#     st.title("⚙️ Settings")
#     st.subheader("💒 Profile Mode Active")
#     st.write(f"Currently viewing: **{selected_profile}**")
#     st.subheader("📥 Excel Import / 📤 Excel Export")
#     st.info("The project includes a safe Excel import/export service. First configure Supabase and run the schema. Then use the importer script to map your actual bride/groom workbook sheets into the corresponding tables.")
#     st.code("python tools/import_excel.py --groom path/to/groom.xlsx --bride path/to/bride.xlsx", language="bash")
#     st.code("python tools/export_excel.py --output wedding_backup.xlsx", language="bash")
#     st.subheader("Wedding Settings")
#     st.write(f"Wedding date: **{wd.strftime('%d %B %Y')}**")
#     st.write("Wedding ID:", st.session_state.wedding_id)
