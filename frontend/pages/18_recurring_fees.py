"""
Page 12 — Recurring Fees.

Cross-project view of all active recurring fees: next due dates, occurrence
history, split details, and quick actions (skip, mark invoiced manually).
"""
import sys
import os
from datetime import date as date_type

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd

import backend.db as db
from shared.ui import require_auth, faceted_filters, go_invoice

require_auth()

st.title("Recurring Fees")
st.caption(
    "All active recurring fees across every project. "
    "Use this page to monitor upcoming billing, skip occurrences, and record manual invoicing. "
    "To add or edit fees, go to **Project Overview**."
)

today_iso = date_type.today().isoformat()

BILLING_TYPE_LABELS = {
    "we_bill":       "We bill client",
    "third_party_bills": "Third-party bills us",
}
FREQ_LABELS = {
    "monthly": "Monthly", "quarterly": "Quarterly",
    "semi-annual": "Semi-annual", "annual": "Annual",
}

# ------------------------------------------------------------------
# Load data
# ------------------------------------------------------------------

@st.cache_data(ttl=60)
def _load():
    return db.get_all_recurring_fees(status="Active")

fees = _load()

if _msg := st.session_state.pop("_rf_msg", None):
    st.success(_msg)

if not fees:
    st.info("No active recurring fees found. Add fees via **Project Overview**.")
    st.stop()

# ------------------------------------------------------------------
# Summary metrics
# ------------------------------------------------------------------

overdue     = [f for f in fees if f.get("next_due") and f["next_due"] < today_iso]
due_30      = [f for f in fees if f.get("next_due") and today_iso <= f["next_due"] <= date_type.today().replace(day=min(date_type.today().day, 28)).isoformat()]
we_bill     = [f for f in fees if f["billing_type"] == "we_bill"]
third_party = [f for f in fees if f["billing_type"] == "third_party_bills"]

# Simpler: due within 30 days from today
from datetime import timedelta
in_30_days = (date_type.today() + timedelta(days=30)).isoformat()
due_soon = [f for f in fees if f.get("next_due") and today_iso <= f["next_due"] <= in_30_days]

sm1, sm2, sm3, sm4 = st.columns(4)
sm1.metric("Active Fees",    len(fees))
sm2.metric("Overdue",        len(overdue),  delta=f"{len(overdue)} past due" if overdue else None, delta_color="inverse")
sm3.metric("Due within 30d", len(due_soon))
sm4.metric("We Bill / Recv", f"{len(we_bill)} / {len(third_party)}")

if overdue:
    st.error(
        f"⚠️ **{len(overdue)} fee(s) with overdue occurrences** — next due date already passed."
    )

st.divider()

# ------------------------------------------------------------------
# Filters
# ------------------------------------------------------------------

_match = faceted_filters(fees, [
    {"key": "rf_client",  "label": "Client",       "get": lambda f: f["client_name"]},
    {"key": "rf_project", "label": "Project",      "get": lambda f: f["project_name"]},
    {"key": "rf_btype",   "label": "Billing type", "get": lambda f: BILLING_TYPE_LABELS.get(f["billing_type"], f["billing_type"])},
])
filtered = [f for f in fees if _match(f)]

if not filtered:
    st.info("No fees match the selected filters.")
    st.stop()

# ------------------------------------------------------------------
# Fee list
# ------------------------------------------------------------------

st.markdown(f"**{len(filtered)} active fee(s)**")
st.caption(
    "🔴 Overdue — due date has passed and not yet invoiced  ·  "
    "🟡 Due within 30 days  ·  "
    "🟢 Scheduled (more than 30 days away)"
)

for fee in filtered:
    next_due     = fee.get("next_due") or "—"
    next_amt     = float(fee.get("next_amount") or 0)
    next_split   = float(fee.get("next_split_amount") or 0)
    is_overdue   = next_due != "—" and next_due < today_iso
    is_due_soon  = (not is_overdue and next_due != "—"
                    and next_due <= in_30_days)

    icon = "🔴" if is_overdue else ("🟡" if is_due_soon else "🟢")
    bt_label = BILLING_TYPE_LABELS.get(fee["billing_type"], fee["billing_type"])
    code_str = f"{fee['client_code']}{fee['client_suffix']}" + (f" — {fee['code_name']}" if fee.get("code_name") else "")

    title = (
        f"{icon} **{fee['client_name']}** › {fee['project_name']} "
        f"| {fee['description']} "
        f"| {FREQ_LABELS.get(fee['frequency'], fee['frequency'])} "
        f"| Next: {next_due} (€{next_amt:,.0f})"
    )

    with st.expander(title, expanded=is_overdue):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Billing type",    bt_label)
        c2.metric("Frequency",       FREQ_LABELS.get(fee["frequency"], fee["frequency"]))
        c3.metric("Base fee (€/yr)", f"€{float(fee['fee_amount']):,.2f}")
        c4.metric("Occurrences",     f"{fee['invoiced_count']} invoiced / {fee['pending_count']} pending")

        if fee["billing_type"] == "third_party_bills" and fee.get("split_party"):
            st.info(
                f"Split with **{fee['split_party']}** — "
                f"our share next period: €{next_split:,.2f}"
            )

        d1, d2, d3 = st.columns(3)
        d1.markdown(f"**Project code:** {code_str}")
        d2.markdown(f"**Coverage start:** {fee['coverage_start'] or '—'}")
        d3.markdown(f"**Expected end:** {fee['expected_end'] or 'Rolling (no end)'}")

        if fee.get("notes"):
            st.caption(f"Notes: {fee['notes']}")

        st.markdown("---")

        # ---- Upcoming occurrences --------------------------------
        occurrences  = db.get_occurrences(fee["id"])
        # Upcoming = future pending; History = past-dated (any status, incl. overdue pending)
        upcoming_occ = [o for o in occurrences if o["status"] == "pending" and o["due_date"] >= today_iso]
        past_occ     = [o for o in occurrences if o["due_date"] < today_iso]

        col_upcoming, col_history = st.columns([2, 1])

        with col_upcoming:
            st.markdown("**Upcoming (pending)**")
            st.caption(
                "💾 Save — override the amount for this period  ·  "
                "Skip — mark this period as waived (no invoice needed)"
            )
            if upcoming_occ:
                show_occ = upcoming_occ[:6]
                for occ in show_occ:
                    is_late = occ["due_date"] < today_iso
                    occ_icon = "🔴" if is_late else "⏳"
                    with st.form(key=f"occ_rf_{occ['id']}"):
                        oc1, oc2, oc3, oc4, oc5, oc6 = st.columns([2, 2, 2, 1, 1, 2])
                        oc1.markdown(f"{occ_icon} **{occ['due_date']}**")
                        new_amt = oc2.number_input(
                            "Amount (€)", value=float(occ["amount"]),
                            min_value=0.0, step=100.0, key=f"ramt_{occ['id']}",
                        )
                        new_spl = oc3.number_input(
                            "Split (€)", value=float(occ["split_amount"] or 0),
                            min_value=0.0, step=100.0, key=f"rspl_{occ['id']}",
                        )
                        save_clicked = oc4.form_submit_button("💾")
                        skip_clicked = oc5.form_submit_button("Skip")
                        invoice_clicked = (
                            oc6.form_submit_button("Invoice this →")
                            if fee["billing_type"] == "we_bill" else False
                        )
                        if invoice_clicked:
                            go_invoice(fee["project_id"], occ["id"])
                        if save_clicked:
                            db.update_occurrence_amount(occ["id"], new_amt, new_spl)
                            st.success(f"{occ['due_date']} updated.")
                            st.cache_data.clear()
                            st.rerun()
                        if skip_clicked:
                            db.skip_occurrence(occ["id"], note="Skipped manually")
                            st.success(f"{occ['due_date']} skipped.")
                            st.cache_data.clear()
                            st.rerun()

                if len(upcoming_occ) > 6:
                    st.caption(f"… and {len(upcoming_occ) - 6} more pending")
            else:
                st.caption("No upcoming pending occurrences.")

        with col_history:
            st.markdown("**History**")
            if past_occ:
                df_hist = pd.DataFrame([{
                    "Date":   o["due_date"],
                    "Status": ("Issued & paid (user input)" if o["notes"] == db.SETTLED_NOTE
                               else o["status"].capitalize()),
                    "€":      f"{float(o['amount']):,.0f}",
                } for o in past_occ[-5:]])
                st.dataframe(df_hist, use_container_width=True, hide_index=True)
                if len(past_occ) > 5:
                    st.caption(f"Showing last 5 of {len(past_occ)}")
            else:
                st.caption("No past occurrences yet.")

        # ---- Past periods settled on user input ------------------
        past_pending = [o for o in past_occ if o["status"] == "pending"]
        settled = [o for o in occurrences
                   if o["status"] == "invoiced" and o["invoice_id"] is None
                   and o["notes"] == db.SETTLED_NOTE]
        if past_pending or settled:
            st.markdown("---")
            st.markdown("**Past periods already issued and paid**")
            st.caption(
                "Clears the reminder without an invoice number or date: no invoice or revenue "
                "is recorded. To link a real invoice later, undo first."
            )
            for rows, form_key, label, button, action, done in (
                (past_pending, "settle", "Past pending periods", "Mark issued and paid (user input)",
                 db.settle_occurrences, "marked as issued and paid"),
                (settled, "unsettle", "Marked by user input", "Undo (back to pending)",
                 db.unsettle_occurrences, "returned to pending"),
            ):
                if not rows:
                    continue
                labels = {o["id"]: f"{o['due_date']}  (€{float(o['amount']):,.0f})" for o in rows}
                with st.form(key=f"{form_key}_{fee['id']}", clear_on_submit=True):
                    picked = st.multiselect(label, list(labels), format_func=labels.get)
                    if st.form_submit_button(button) and picked:
                        n = action(picked)
                        st.session_state["_rf_msg"] = f"{fee['description']}: {n} period(s) {done}."
                        st.cache_data.clear()
                        st.rerun()

        # ---- Manual invoice tab ---------------------------------
        st.markdown("---")
        st.markdown("**Link occurrence to an existing invoice**")
        st.caption(
            "Selects a real invoice from the database and creates a proper link. "
            "Includes overdue pending occurrences so past periods can be reconciled. "
            "For normal invoicing, use **Generate Invoice** and select this fee."
        )

        # All pending occurrences (future + overdue) are eligible for linking
        all_pending_occ  = [o for o in occurrences if o["status"] == "pending"]
        # All of the client's invoices: a fee's invoice can sit under a sibling project
        linked_ids = db.get_linked_invoice_ids()
        client_invoices = sorted(
            (i for i in db.get_invoices(client_id=fee["client_id"])
             if i.status != "cancelled" and i.type != "Credit Note"),
            key=lambda i: i.date, reverse=True,
        )
        client_invoices.sort(key=lambda i: i.id in linked_ids)   # unlinked first, newest first

        if all_pending_occ:
            if not client_invoices:
                st.info(
                    "No invoices found for this client. "
                    "Create one via **Generate Invoice** before linking here."
                )
            else:
                with st.form(key=f"manual_inv_{fee['id']}"):
                    mi1, mi2 = st.columns(2)
                    occ_options = {
                        o["id"]: (
                            f"{o['due_date']}  (€{float(o['amount']):,.0f})"
                            + ("  🔴 overdue" if o["due_date"] < today_iso else "")
                        )
                        for o in all_pending_occ
                    }
                    inv_labels = {
                        inv.id: (
                            f"{fee['client_name']}  ·  "
                            f"{inv.project_name or fee['project_name']}  ·  "
                            f"{inv.invoice_number}  ·  {inv.date}  ·  "
                            f"€{inv.amount:,.0f}  ·  {inv.status.capitalize()}"
                            + ("  ·  already linked to a fee" if inv.id in linked_ids else "")
                        )
                        for inv in client_invoices
                    }
                    inv_numbers = {inv.id: inv.invoice_number for inv in client_invoices}
                    selected_occ_id = mi1.selectbox(
                        "Occurrence",
                        options=list(occ_options.keys()),
                        format_func=lambda x: occ_options[x],
                    )
                    selected_inv_id = mi2.selectbox(
                        "Invoice to link",
                        options=list(inv_labels.keys()),
                        format_func=lambda x: inv_labels[x],
                    )
                    if st.form_submit_button("Mark Invoiced"):
                        db.invoice_occurrence(selected_occ_id, invoice_id=selected_inv_id)
                        st.success(
                            f"Occurrence linked to invoice {inv_numbers[selected_inv_id]}."
                        )
                        st.cache_data.clear()
                        st.rerun()
        else:
            st.info("No pending occurrences to link.")

# ------------------------------------------------------------------
# Summary table
# ------------------------------------------------------------------

st.divider()
st.subheader("Summary Table")

summary_rows = []
for f in filtered:
    summary_rows.append({
        "Client":        f["client_name"],
        "Project":       f["project_name"],
        "Description":   f["description"],
        "Billing":       BILLING_TYPE_LABELS.get(f["billing_type"], f["billing_type"]),
        "Frequency":     FREQ_LABELS.get(f["frequency"], f["frequency"]),
        "Annual Fee (€)": float(f["fee_amount"]),
        "Next Due":      f.get("next_due") or "—",
        "Next Amt (€)":  float(f.get("next_amount") or 0),
        "Invoiced":      f["invoiced_count"],
        "Pending":       f["pending_count"],
        "Ends":          f["expected_end"] or "Rolling",
    })

df_sum = pd.DataFrame(summary_rows)
st.dataframe(
    df_sum.style.format({"Annual Fee (€)": "{:,.0f}", "Next Amt (€)": "{:,.0f}"}),
    use_container_width=True, hide_index=True,
)
