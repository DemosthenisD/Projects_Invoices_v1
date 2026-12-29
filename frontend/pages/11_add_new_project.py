"""
Page 11 — Add New Project.

Flat intake form: fill in client, project, and project codes in one place.
On submit the DB creates any missing client record, the project, and all
project codes in the correct tables automatically.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import date
import streamlit as st
import backend.db as db
from shared.ui import require_auth, list_templates, latest_template
from shared.config import BILLING_ARRANGEMENTS, default_billing_arrangement, office_for_code

require_auth()

# Detect if we arrived via "Convert to Project" from Pipeline/CRM
_pipeline_ctx    = st.session_state.pop("_pipeline_convert", None) or {}
_pipeline_id     = _pipeline_ctx.get("id")
_prefill_company = _pipeline_ctx.get("company",     "")
_prefill_desc    = _pipeline_ctx.get("description", "")
_prefill_proj    = _pipeline_ctx.get("prospect",    "")

st.title("Add New Project")
if _pipeline_id:
    st.info(
        f"Converting pipeline prospect **{_prefill_company}** to a full project. "
        "Client name and project name are pre-filled. Complete the remaining details and click Import."
    )
else:
    st.caption(
        "Fill in client, project, and project codes in one form. "
        "If the client already exists (matched by name) its existing record is used. "
        "If the project name already exists under that client it is also reused. "
        "Only genuinely new records are created."
    )

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

PROJECT_STATUSES = ["Active", "On Hold", "Completed", "Prospect"]

# Initialise session state for dynamic project-code rows
st.session_state.setdefault("_np_codes", [{"suffix": "", "name": "", "budget": 0.0,
                                            "date_start": "", "date_end": "", "status": "Active"}])
st.session_state.setdefault("_np_result", None)

# ------------------------------------------------------------------
# Section 1 — Client
# ------------------------------------------------------------------

st.subheader("1. Client")

existing_clients = db.get_clients()
client_names = [c.name for c in existing_clients]

client_mode = st.radio("Client", ["Select existing client", "Create new client"],
                       horizontal=True, label_visibility="collapsed")

if client_mode == "Select existing client":
    sel_name = st.selectbox("Client name", client_names)
    sel_client = next(c for c in existing_clients if c.name == sel_name)
    c_name            = sel_client.name
    c_name_for_inv    = sel_client.name_for_invoices
    c_code            = sel_client.client_code
    c_vat             = sel_client.vat_number
    c_type            = sel_client.client_type
    c_country         = sel_client.country
    st.info(
        f"Code: **{c_code or '—'}** | Invoice name: **{c_name_for_inv or '—'}** | "
        f"VAT: **{c_vat or '—'}** | Type: **{c_type}** | Country: **{c_country or '—'}**"
    )
else:
    col1, col2 = st.columns(2)
    c_name         = col1.text_input("Client name *", value=_prefill_company, placeholder="Internal reference (e.g. ERGO)")
    c_name_for_inv = col2.text_input("Name for invoices *", placeholder="Legal name on invoices")
    col3, col4 = st.columns(2)
    c_code         = col3.text_input("Client code", placeholder="e.g. 0478ERG78")
    c_vat          = col4.text_input("VAT number",  placeholder="e.g. EL123456789")
    col5, col6 = st.columns(2)
    c_type         = col5.selectbox(
        "Client type",
        ["managed", "external", "internal"],
        help="managed = full project tracking; external = basic tracking only; internal = non-billable overhead",
    )
    c_country      = col6.text_input("Country", placeholder="e.g. Cyprus")

st.divider()

# ------------------------------------------------------------------
# Section 2 — Project
# ------------------------------------------------------------------

st.subheader("2. Project")

col1, col2 = st.columns(2)
p_name   = col1.text_input("Project name *", value=_prefill_proj, placeholder="e.g. IFRS17 - P3")
p_desc   = col2.text_input("Description",    value=_prefill_desc, placeholder="Short description")
col3, col4, col5 = st.columns(3)
p_vat    = col3.number_input("VAT %", min_value=0.0, max_value=100.0, value=19.0, step=1.0)
templates = list_templates()
p_tmpl   = col4.selectbox("Invoice Template", templates,
                           index=templates.index(latest_template("template1_v3", templates))
                           if "template1_v3" in templates else 0)
p_status = col5.selectbox("Status", PROJECT_STATUSES)
p_po     = st.text_input("Purchase Order No (optional)", help="Pre-fills invoices raised on this project.")
_arr_default = default_billing_arrangement(c_code)
p_arr = st.selectbox(
    "Managed / billed by", list(BILLING_ARRANGEMENTS),
    index=list(BILLING_ARRANGEMENTS).index(_arr_default),
    format_func=BILLING_ARRANGEMENTS.get,
    key=f"np_arr_{_arr_default}",
    help=f"Suggested from client code {c_code or '—'} · office: {office_for_code(c_code) or 'unknown'}",
)

st.divider()

# ------------------------------------------------------------------
# Section 3 — Project Codes
# ------------------------------------------------------------------

st.subheader("3. Project Codes")
st.caption(
    "Add one row per billing sub-line (client suffix). "
    "Leave **Date Start** blank for a first-time suffix. "
    "Set **Date Start** only when reusing a suffix that was previously used for another project — "
    "time entries on or after that date will be routed to this project."
)

codes = st.session_state["_np_codes"]

# Dynamic add / remove rows
col_add, col_remove, _ = st.columns([1, 1, 6])
if col_add.button("+ Add row"):
    codes.append({"suffix": "", "name": "", "budget": 0.0,
                  "date_start": "", "date_end": "", "status": "Active"})
    st.rerun()
if col_remove.button("- Remove last row") and len(codes) > 1:
    codes.pop()
    st.rerun()

# Header
hcols = st.columns([1.2, 2, 1.2, 1.5, 1.5, 1.5])
for label, col in zip(["Suffix *", "Name", "Budget (€)", "Date Start", "Date End", "Status"], hcols):
    col.markdown(f"**{label}**")

for i, row in enumerate(codes):
    rcols = st.columns([1.2, 2, 1.2, 1.5, 1.5, 1.5])
    row["suffix"]     = rcols[0].text_input("", value=row["suffix"],     key=f"cs_{i}",
                                             placeholder="01", label_visibility="collapsed")
    row["name"]       = rcols[1].text_input("", value=row["name"],       key=f"cn_{i}",
                                             placeholder="e.g. PM workstream", label_visibility="collapsed")
    row["budget"]     = rcols[2].number_input("", value=row["budget"],   key=f"cb_{i}",
                                               min_value=0.0, step=1000.0, label_visibility="collapsed")
    _ds_v = date.fromisoformat(row["date_start"]) if row["date_start"] else None
    _de_v = date.fromisoformat(row["date_end"])   if row["date_end"]   else None
    _ds = rcols[3].date_input("", value=_ds_v, key=f"cds_{i}", label_visibility="collapsed")
    _de = rcols[4].date_input("", value=_de_v, key=f"cde_{i}", label_visibility="collapsed")
    row["date_start"] = _ds.isoformat() if _ds else ""
    row["date_end"]   = _de.isoformat() if _de else ""
    row["status"]     = rcols[5].selectbox("", ["Active", "On Hold", "Completed"], key=f"cst_{i}",
                                            label_visibility="collapsed")

st.divider()

# ------------------------------------------------------------------
# Validation & Submit
# ------------------------------------------------------------------

if st.button("Import to Database", type="primary"):
    errors = []
    if not c_name.strip():
        errors.append("Client name is required.")
    if client_mode == "Create new client" and not c_name_for_inv.strip():
        errors.append("Name for invoices is required when creating a new client.")
    if not p_name.strip():
        errors.append("Project name is required.")
    valid_codes = [r for r in codes if r["suffix"].strip()]
    # Codes are optional for external/internal clients; required for managed
    if not valid_codes and c_type == "managed":
        errors.append("At least one project code (suffix) is required for managed clients.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        created = {"client": False, "project": False, "codes": []}
        try:
            # 1. Client
            client_id = db.add_client(
                name=c_name.strip(),
                name_for_invoices=c_name_for_inv.strip() or c_name.strip(),
                client_code=c_code.strip(),
                vat_number=c_vat.strip(),
                client_type=c_type,
                country=c_country.strip() if client_mode == "Create new client" else c_country,
            )
            existing_match = next((c for c in existing_clients if c.name == c_name.strip()), None)
            created["client"] = existing_match is None

            # 2. Project
            project_id = db.add_project(
                client_id=client_id,
                name=p_name.strip(),
                description=p_desc.strip(),
                vat_pct=p_vat,
                template=p_tmpl,
                status=p_status,
                billing_arrangement=p_arr,
                po_number=p_po,
            )

            # Check if project already existed
            existing_projects = db.get_projects(client_id=client_id)
            existing_proj = next((p for p in existing_projects if p.name == p_name.strip()), None)
            created["project"] = existing_proj is None or existing_proj.id == project_id

            # 3. Project codes
            for r in valid_codes:
                new_id = db.add_project_code(
                    project_id=project_id,
                    client_suffix=r["suffix"].strip(),
                    name=r["name"].strip(),
                    description="",
                    budget_amount=r["budget"],
                    status=r["status"],
                    date_start=r["date_start"].strip(),
                    date_end=r["date_end"].strip(),
                )
                created["codes"].append((r["suffix"].strip(), new_id))

            # If converting a pipeline prospect, link it back to the new project
            if _pipeline_id:
                try:
                    db.convert_prospect_to_project(_pipeline_id, project_id)
                    created["pipeline_linked"] = True
                except Exception as exc:
                    created["pipeline_link_error"] = str(exc)

            st.session_state["_np_result"] = {"success": True, "created": created,
                                               "client_name": c_name.strip(),
                                               "project_name": p_name.strip()}
            # Reset code rows
            st.session_state["_np_codes"] = [{"suffix": "", "name": "", "budget": 0.0,
                                               "date_start": "", "date_end": "", "status": "Active"}]
            st.rerun()

        except Exception as exc:
            st.error(f"Import failed: {exc}")

# ------------------------------------------------------------------
# Result banner
# ------------------------------------------------------------------

if result := st.session_state.pop("_np_result", None):
    if result.get("success"):
        c = result["created"]
        lines = []
        if c["client"]:
            lines.append(f"New client **{result['client_name']}** created.")
        else:
            lines.append(f"Existing client **{result['client_name']}** used.")
        if c["project"]:
            lines.append(f"New project **{result['project_name']}** created.")
        else:
            lines.append(f"Existing project **{result['project_name']}** used.")
        if c["codes"]:
            lines.append(f"{len(c['codes'])} project code(s) added: " +
                         ", ".join(s for s, _ in c["codes"]))
        if c.get("pipeline_linked"):
            lines.append("Pipeline prospect converted and linked to this project.")
        st.success("  \n".join(lines))
        if c.get("pipeline_link_error"):
            st.warning(f"Project created but pipeline link failed: {c['pipeline_link_error']}")
