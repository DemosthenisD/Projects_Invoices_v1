"""
Page 0 — Generate Invoice.

Flow:
  1. Select client  → address and VAT number auto-fill
  2. Select project → description and template auto-fill
  3. Enter amount and date → invoice number auto-suggested
  4. Generate DOCX / PDF → download → save record to DB
"""
import sys
import os
from contextlib import nullcontext
from datetime import date as date_type

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import backend.db as db
from backend.invoice_gen import generate_invoice, convert_to_pdf
from shared.ui import require_auth, list_templates, latest_template

require_auth()

# Reset each render; re-set below only when allocations are entered and balance.
st.session_state.pop("_inv_allocations", None)

# ------------------------------------------------------------------
# Page setup
# ------------------------------------------------------------------

st.title("Generate Invoice")

# ------------------------------------------------------------------
# Load reference data (cached for the session)
# ------------------------------------------------------------------

@st.cache_data(ttl=300)
def _clients():
    return db.get_clients()


@st.cache_data(ttl=300)
def _addresses(client_id: int):
    return db.get_addresses(client_id)


@st.cache_data(ttl=300)
def _projects(client_id: int, include_completed: bool = False):
    if include_completed:
        return [p for p in db.get_projects(client_id=client_id)
                if p.status in ("Active", "Completed", "On Hold")]
    return db.get_projects(client_id=client_id, status="Active")


@st.cache_data(ttl=300)
def _all_projects(include_completed: bool = False):
    if include_completed:
        return [p for p in db.get_projects()
                if p.status in ("Active", "Completed", "On Hold")]
    return db.get_projects(status="Active")


@st.cache_data(ttl=60)
def _invoices():
    return db.get_invoices()




# ------------------------------------------------------------------
# Pre-fill coming from another page (e.g. "Invoice this" on a billing reminder)
# ------------------------------------------------------------------

_pf = st.session_state.pop("gi_prefill", None)
_pf_expand = False
if _pf:
    _pf_proj = next((x for x in db.get_projects() if x.id == _pf["project_id"]), None)
    _pf_client = next((x for x in _clients() if _pf_proj and x.id == _pf_proj.client_id), None)
    if _pf_proj and _pf_client:
        st.session_state["gi_doc_type"] = "Invoice"
        st.session_state["gi_mode"] = "Quick search"
        st.session_state["gi_incl"] = _pf_proj.status != "Active"
        st.session_state["gi_quick_sel"] = f"{_pf_client.name} — {_pf_proj.name}"
        if _pf.get("occurrence_id"):
            st.session_state["gen_inv_occ"] = int(_pf["occurrence_id"])
            _pf_expand = True

# ------------------------------------------------------------------
# Selection mode
# ------------------------------------------------------------------

col_type, col_mode, col_comp = st.columns([2, 3, 2])
doc_type = col_type.radio(
    "Document type",
    ["Invoice", "Credit Note"],
    horizontal=True,
    help="Credit Notes are stored with negative amounts and negate a previously issued invoice.",
    key="gi_doc_type",
)
selection_mode = col_mode.radio(
    "Start from:",
    ["Client → Project", "Project → Client", "Quick search"],
    horizontal=True,
    key="gi_mode",
    help="Quick search: one searchable Client — Project box, recent projects, and collapsed details.",
)
include_completed = col_comp.checkbox(
    "Include completed projects",
    value=False,
    help="Show Active, On Hold, and Completed projects (not just Active).",
    key="gi_incl",
)

if doc_type == "Credit Note":
    st.info(
        "**Credit Note mode** — enter the amount to be credited (positive). "
        "It will be stored as a negative amount. Assign the same project as the original invoice."
    )
    _inv_list = _invoices()
    if _inv_list:
        _inv_opts = {"— none —": ""}
        for _i in sorted(_inv_list,
                         key=lambda x: (x.year, int(x.invoice_number) if x.invoice_number.isdigit() else 0),
                         reverse=True):
            _inv_opts[f"{_i.invoice_number}/{_i.year}  €{_i.amount:,.0f}  [{_i.status}]"] = _i.invoice_number
        _sel = st.selectbox("Original Invoice (optional)", list(_inv_opts.keys()),
                            help="Invoice being credited. For record-keeping only.")
        related_invoice_number = _inv_opts[_sel]
    else:
        related_invoice_number = st.text_input("Original Invoice No (optional)",
                                               placeholder="e.g. 12/2026")
else:
    related_invoice_number = ""

all_clients = _clients()
if not all_clients:
    st.error("No clients found. Add clients in the Clients & Projects page first.")
    st.stop()

# ------------------------------------------------------------------
# Step 1 — Client or Project (depending on mode)
# ------------------------------------------------------------------

_quick = selection_mode == "Quick search"

if _quick:
    all_projs = _all_projects(include_completed)
    if not all_projs:
        st.error("No active projects found.")
        st.stop()
    client_by_id = {c.id: c for c in all_clients}

    def _plabel(p):
        return f"{client_by_id[p.client_id].name} — {p.name}" if p.client_id in client_by_id else p.name

    by_label = {_plabel(p): p for p in all_projs}
    proj_labels = sorted(by_label)

    _recent: list[str] = []
    for _i in sorted(_invoices(), key=lambda x: x.id, reverse=True):
        _rp = next((p for p in all_projs if p.id == _i.project_id), None)
        if _rp and _plabel(_rp) not in _recent:
            _recent.append(_plabel(_rp))
        if len(_recent) == 5:
            break
    if _recent:
        st.caption("Recently invoiced - click to select:")
        for _col, _lab in zip(st.columns(len(_recent)), _recent):
            if _col.button(_lab, key=f"gi_recent_{_lab}", use_container_width=True):
                st.session_state["gi_quick_sel"] = _lab
    if st.session_state.get("gi_quick_sel") not in by_label:
        st.session_state.pop("gi_quick_sel", None)
    selected_label = st.selectbox("Client — Project (click and type to search)", proj_labels, key="gi_quick_sel")
    project = by_label[selected_label]
    client = client_by_id[project.client_id]
    selected_project_name = project.name

elif selection_mode == "Project → Client":
    all_projs = _all_projects(include_completed)
    if not all_projs:
        st.error("No active projects found.")
        st.stop()
    client_by_id = {c.id: c for c in all_clients}
    proj_labels = [
        f"{client_by_id[p.client_id].name} — {p.name}"
        if p.client_id in client_by_id else p.name
        for p in all_projs
    ]
    selected_label = st.selectbox("Project", proj_labels)
    project = all_projs[proj_labels.index(selected_label)]
    client = client_by_id[project.client_id]
    selected_project_name = project.name
    st.caption(f"Client auto-selected: **{client.name}**")
else:
    # Client → Project: type filter then client dropdown
    CLIENT_TYPES = ["All", "managed", "external", "internal"]
    type_filter = st.radio(
        "Client type", CLIENT_TYPES, horizontal=True, index=1,
        help="Filter the client list by type before selecting.",
    )
    if type_filter == "All":
        clients = all_clients
    else:
        clients = [c for c in all_clients if c.client_type == type_filter]

    if not clients:
        st.info(f"No {type_filter} clients found.")
        st.stop()

    client_names = [c.name for c in clients]
    selected_client_name = st.selectbox("Client", client_names)
    client = next(c for c in clients if c.name == selected_client_name)

    projects = _projects(client.id, include_completed)
    project_names = [p.name for p in projects] if projects else []

    if project_names:
        selected_project_name = st.selectbox("Project", project_names)
        project = next(p for p in projects if p.name == selected_project_name)
    else:
        st.info("No active projects for this client.")
        selected_project_name = st.text_input("Project name", value="")
        project = None

_details = (st.expander("Invoice details (auto-filled from client & project) - click to review or edit")
            if _quick else nullcontext())
with _details:
    col1, col2 = st.columns(2)

    with col1:
        addresses = _addresses(client.id)
        address_options = [
            "\n".join(line.rstrip() for line in a.address.splitlines())
            for a in addresses
        ]
        if address_options:
            address = st.selectbox("Address", address_options)
        else:
            address = st.text_input("Address", placeholder="Enter billing address")

    with col2:
        vat_no = st.text_input("Client VAT No", value=client.vat_number or "")

    # ------------------------------------------------------------------
    # Step 2 — Defaults from project
    # ------------------------------------------------------------------

    if project:
        default_description = project.description
        default_vat_pct = project.vat_pct
        default_template = project.template
    else:
        default_description = ""
        default_vat_pct = 0.0
        default_template = "template1_v3"

    po_number = st.text_input(
        "Purchase Order No (optional)",
        value=project.po_number if project else "",
        key=f"gi_po_{project.id if project else 0}",
        help="Pre-filled from the project. Printed on the invoice when filled in.",
    )
    description = st.text_area("Description (shown on invoice)", value=default_description, height=80)
    comment = st.text_input("Internal comment (not shown on invoice)", placeholder="e.g. PO reference, notes for accounting…")

    col1, col2 = st.columns(2)
    with col1:
        vat_pct = st.number_input("VAT %", min_value=0.0, max_value=100.0,
                                   value=float(default_vat_pct or 0.0), step=1.0)
    with col2:
        available_templates = list_templates()
        default_template = latest_template(default_template, available_templates)
        template_index = (
            available_templates.index(default_template)
            if default_template and default_template in available_templates
            else 0
        )
        template_name = st.selectbox("Invoice Template", available_templates, index=template_index)
if _quick:
    st.caption(
        f"Using: VAT {vat_pct:.0f}% · template **{template_name}** · "
        f"address: {(address or '—').splitlines()[0] if address else '—'}"
    )

# ------------------------------------------------------------------
# Step 2b — Link to recurring fee occurrence (optional)
# ------------------------------------------------------------------

linked_occurrence_id: int | None = None
_occ_prefill_amount: float | None = None

if project and doc_type == "Invoice":
    @st.cache_data(ttl=60)
    def _pending_we_bill(proj_id: int) -> list[dict]:
        all_occ = db.get_pending_occurrences(project_id=proj_id, days_ahead=1825)
        return [o for o in all_occ if o["billing_type"] == "we_bill"]

    pending_occ = _pending_we_bill(project.id)

    if pending_occ:
        with st.expander("Link to Recurring Fee Occurrence (optional)", expanded=_pf_expand or len({o["fee_description"] for o in pending_occ}) > 1):
            st.caption(
                "Select a pending occurrence to pre-fill the amount and automatically "
                "mark it as invoiced when this invoice is saved."
            )
            occ_opts: dict[str | int, str] = {"none": "— Do not link —"}
            for o in pending_occ:
                overdue_flag = " ⚠️ overdue" if o["due_date"] < date_type.today().isoformat() else ""
                label = (
                    f"{o['fee_description']}  |  Due {o['due_date']}{overdue_flag}"
                    f"  |  €{float(o['amount']):,.2f}"
                )
                occ_opts[o["id"]] = label

            selected_occ_key = st.selectbox(
                "Pending occurrence",
                options=list(occ_opts.keys()),
                format_func=lambda x: occ_opts[x],
                key="gen_inv_occ",
            )
            if selected_occ_key != "none":
                linked_occurrence_id = int(selected_occ_key)
                matched = next(o for o in pending_occ if o["id"] == linked_occurrence_id)
                _occ_prefill_amount = float(matched["amount"])
                st.info(
                    f"Amount pre-filled from occurrence: **€{_occ_prefill_amount:,.2f}**. "
                    "You can override it below. "
                    "The occurrence will be marked **invoiced** when you click Generate Invoice."
                )

# ------------------------------------------------------------------
# Step 3 — Amount, Date, Invoice ID
# ------------------------------------------------------------------

col1, col2, col3, col4 = st.columns([2, 2, 2, 2])

with col1:
    invoice_date = st.date_input("Invoice Date", value=date_type.today(),
                                  help="Date will appear on the invoice as DD/MM/YYYY.")
    year = invoice_date.year

with col2:
    amount = st.number_input(
        "Amount (net, €)",
        min_value=0.0,
        step=100.0,
        value=float(_occ_prefill_amount) if _occ_prefill_amount is not None else 0.0,
    )

with col3:
    suggested_no = db.get_next_invoice_number(year)
    invoice_number = st.text_input(
        "Invoice ID",
        value=str(suggested_no),
        help="Sequential log counter per year. Auto-suggested; override if needed.",
    )

with col4:
    invoice_ref = f"{invoice_number}/{year}"
    st.text_input(
        "Invoice No (on invoice)",
        value=invoice_ref,
        disabled=True,
        help="This is how the Invoice No will appear on the invoice document.",
    )

_dup_id = bool(invoice_number.strip()) and db.invoice_number_exists(year, invoice_number)
if _dup_id:
    st.error(
        f"Invoice ID {invoice_number.strip()}/{year} is already used by another invoice. "
        f"Next free ID: {db.get_next_invoice_number(year)}."
    )

vat_amount = round(amount * vat_pct / 100, 2)
gross = round(amount + vat_amount, 2)

st.markdown(
    f"**VAT ({vat_pct:.0f}%):** €{vat_amount:,.2f} &nbsp;|&nbsp; "
    f"**Gross:** €{gross:,.2f}"
)

# ------------------------------------------------------------------
# Step 3b — Project Code Allocation (optional)
# ------------------------------------------------------------------

if project and amount > 0:
    codes = db.get_project_codes(project_id=project.id, status="Active")
    if codes:
        with st.expander("Project Code Allocation (optional)", expanded=False):
            st.caption(
                "Allocate this invoice's net amount across project codes. "
                "Leave all amounts at 0 to use automatic **pro-rata by budget** allocation."
            )
            alloc_inputs = {}
            total_budget = sum(c.budget_amount for c in codes)
            for c in codes:
                prorata = (
                    round(amount * c.budget_amount / total_budget, 2)
                    if total_budget > 0
                    else round(amount / len(codes), 2)
                )
                label = f"{c.client_code}-{c.client_suffix}" + (f" | {c.name}" if c.name else "")
                hint  = f"pro-rata: €{prorata:,.2f}" if c.budget_amount else "pro-rata: equal split"
                alloc_inputs[c.id] = st.number_input(
                    label, min_value=0.0, step=100.0, value=0.0,
                    help=hint, key=f"alloc_{c.id}"
                )
            total_alloc = sum(alloc_inputs.values())
            if total_alloc > 0:
                diff = round(amount - total_alloc, 2)
                if abs(diff) > 0.01:
                    st.warning(f"Allocations sum to €{total_alloc:,.2f} — must equal net amount €{amount:,.2f} (difference: €{diff:,.2f}).")
                else:
                    st.success(f"Allocations balance: €{total_alloc:,.2f} ✓")
                    st.session_state["_inv_allocations"] = [
                        {"project_code_id": cid, "amount": amt}
                        for cid, amt in alloc_inputs.items() if amt > 0
                    ]
            else:
                st.session_state.pop("_inv_allocations", None)
                st.info("No manual allocation entered — pro-rata by budget will be applied automatically.")

# ------------------------------------------------------------------
# Step 4 — Format & Generate
# ------------------------------------------------------------------

with st.expander("Advanced"):
    fmt = st.radio("Output format", ["PDF", "DOCX"], horizontal=True)
    expenses_net = st.number_input("Expenses (net, €)", min_value=0.0, step=10.0)
    expenses_vat = st.number_input("Expenses VAT (€)", min_value=0.0, step=1.0)

st.divider()

col_gen, col_save = st.columns([1, 3])
generate_clicked = col_gen.button("Generate Invoice", type="primary")
st.caption(
    "Clicking **Generate Invoice** creates the DB record and saves the file to the `exports/` folder "
    "(e.g. `exports/2025_42_ClientName_Invoice.pdf`). "
    "The **Download** button that appears after is a convenience copy — "
    "the file is already saved locally even if you do not click Download."
)

if generate_clicked:
    if not amount:
        st.error("Amount must be greater than zero.")
        st.stop()
    if _dup_id:
        st.error("Invoice ID already in use - change it before generating.")
        st.stop()

    # Credit notes: flip sign so stored amounts are negative
    signed_amount     = -round(amount, 2)     if doc_type == "Credit Note" else round(amount, 2)
    signed_vat        = -round(vat_amount, 2) if doc_type == "Credit Note" else round(vat_amount, 2)
    signed_exp_net    = -round(expenses_net, 2)  if doc_type == "Credit Note" else round(expenses_net, 2)
    signed_exp_vat    = -round(expenses_vat, 2)  if doc_type == "Credit Note" else round(expenses_vat, 2)

    total_net     = round(signed_amount + signed_exp_net, 2)
    total_vat     = round(signed_vat + signed_exp_vat, 2)
    invoice_total = round(total_net + total_vat, 2)

    # Template placeholder mapping (all templates use {{placeholderN}} keys):
    # placeholder1 = client name, 2 = address, 3 = client VAT no,
    # 4 = date, 5 = invoice no, 6 = year (v1/v2 templates only),
    # 7 = description, 8 = net fee, 9 = VAT fee,
    # 8_Exp/9_Exp = expenses, 8_Tot/9_Tot = totals, 10 = invoice total
    data = {
        "placeholder1":    client.name_for_invoices or client.name,
        "placeholder2":    address,
        "placeholder3":    vat_no,
        "placeholder4":    invoice_date.strftime("%d/%m/%Y"),
        "placeholder5":    invoice_ref,
        "placeholder6":    str(year),
        "placeholder7":    description or selected_project_name,
        "placeholder8":    f"{signed_amount:,.2f}",
        "placeholder9":    f"{signed_vat:,.2f}",
        "placeholder8_Exp": f"{signed_exp_net:,.2f}",
        "placeholder9_Exp": f"{signed_exp_vat:,.2f}",
        "placeholder8_Tot": f"{total_net:,.2f}",
        "placeholder9_Tot": f"{total_vat:,.2f}",
        "placeholder10":   f"{invoice_total:,.2f}",
        "placeholder_po":  f"PO #{po_number.strip()}" if po_number.strip() else "",
    }

    with st.spinner("Generating document…"):
        try:
            docx_path = generate_invoice(data, template_name, fmt)
        except FileNotFoundError as e:
            st.error(str(e))
            st.stop()

        output_path = docx_path
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        if fmt == "PDF":
            try:
                output_path = convert_to_pdf(docx_path)
                mime = "application/pdf"
            except Exception as e:
                st.warning(f"PDF conversion failed: {e} The invoice is still recorded, with the "
                           "Word file: save it as PDF from Word.")
                fmt = "DOCX"

    # Save record to DB
    project_id = project.id if project else 0
    saved_invoice_id = db.add_invoice(
        client_id=client.id,
        invoice_number=invoice_number,
        year=year,
        date=invoice_date.isoformat(),
        amount=signed_amount,
        vat_amount=signed_vat,
        vat_pct=vat_pct,
        project_id=project_id,
        address=address,
        project_name=selected_project_name,
        description=description,
        template_used=template_name,
        fmt=fmt,
        file_path=output_path,
        expenses_net=signed_exp_net,
        expenses_vat=signed_exp_vat,
        allocations=st.session_state.get("_inv_allocations") or None,
        comment=comment,
        doc_type=doc_type,
        related_invoice_number=related_invoice_number,
        po_number=po_number,
    )
    st.session_state.pop("_inv_allocations", None)

    # Mark the linked occurrence as invoiced
    if linked_occurrence_id:
        db.invoice_occurrence(linked_occurrence_id, invoice_id=saved_invoice_id)

    with open(output_path, "rb") as f:
        file_bytes = f.read()

    file_ext = "pdf" if fmt == "PDF" else "docx"
    download_name = f"{year}_{invoice_number}_{client.client_code or client.name}_Invoice.{file_ext}"

    _occ_note = " · Recurring occurrence marked as invoiced." if linked_occurrence_id else ""
    st.success(f"{doc_type} generated and saved. Invoice No {invoice_ref} (ID: {invoice_number}) — {client.name}{_occ_note}")
    st.download_button(
        label=f"Download {fmt}",
        data=file_bytes,
        file_name=download_name,
        mime=mime,
    )
    st.page_link("pages/2_invoice_log.py", label="View in Invoice Log →", icon="📋")
