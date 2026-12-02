# InvoiceApp — User Manual

## What This App Is For

InvoiceApp is a personal billing management tool for Milliman Cyprus. It lets you:

- Generate professional invoices and credit notes from Word templates and download them as PDF or DOCX.
- Maintain a log of all invoices with sorting, filtering, partial-payment tracking, and Excel export.
- Manage clients, projects, and project codes (billing codes).
- Import monthly time-charge reports and see billable amounts per project/code.
- Track write-offs against projects with pro-rata or ad-hoc allocation.
- Manage the sales pipeline — track prospects from first contact through conversion to a live project.
- View a dashboard of key financial metrics.
- Run annual consultant reviews with bonus calculation and performance scoring.
- Close out completed projects — reconcile invoiced amounts against time charges and write off or settle any gap.

---

## How To

Step-by-step guides for the most common tasks. Each guide lists the exact pages and actions in order.

---

### How to Issue an Invoice

1. Go to **Generate Invoice**.
2. Ensure **Document type** is set to **Invoice** (default).
3. Select the **client** — address and VAT number auto-fill.
4. Select the **project** — description, VAT %, and template auto-fill. Tick **Include completed projects** if the project is marked Completed.
5. Enter the **invoice date**, **net amount**, and confirm the auto-suggested **Invoice ID**.
6. *(Optional)* Expand **Project Code Allocation** to manually split the net amount across project codes, or leave at 0 for automatic pro-rata.
7. *(Optional)* Expand **Advanced** to choose PDF vs DOCX and add expense lines.
8. Click **Generate Invoice** — the file is saved to `exports/` and a Download button appears.

---

### How to Issue a Credit Note

1. Go to **Generate Invoice**.
2. Toggle **Document type** to **Credit Note**.
3. *(Optional)* Enter the **Invoice No being credited** (reference only — appears as a caption in the log).
4. Select client and project as normal.
5. Enter the **net amount as a positive number** — it is stored and displayed as negative automatically.
6. Click **Generate Invoice**.
7. The credit note appears in the Invoice Log with a 🔄 icon.

---

### How to Record a Payment on an Invoice

**Full payment:**
1. Go to **1. Invoice Log**.
2. Find the invoice and click **✓ Pay** — records a full payment for the remaining balance with today's date.

**Partial payment:**
1. Go to **1. Invoice Log**.
2. Find the invoice and click **± Part.** to open the inline payment form.
3. Enter the **amount received**, the **date**, and an optional **note**.
4. Click **Record Payment** — invoice status changes to Partial and the Balance updates.
5. Repeat for each subsequent receipt.

**To undo all payments:**
- Click **↩ Reset** — clears all payment records and reverts the invoice to Outstanding.

---

### How to Correct an Invoice (wrong ID, date, amount, client or project)

Use this when the record in the app does not match the invoice you formally issued.

1. Go to **1. Invoice Log**, find the invoice and click **✏️ Edit / void**.
2. Change what is wrong: **Invoice ID**, **date**, **net / VAT / expenses**, **client**, **project**, description, address or comment.
3. *(Optional)* Upload the **formally issued PDF or DOCX** to replace the stored file, so the log points to the real document.
4. Enter a **reason** (required) and click **Save changes**.

What the app does for you:
- Blocks an Invoice ID already used in that year.
- Recalculates payment status if the amount changed, and warns if payments now exceed the invoice.
- Changing the **client/project** recalculates project-code allocations pro-rata and releases any linked recurring-fee occurrence (back to pending).
- Changing the Invoice ID re-points any credit notes that reference it.
- Changing the date to another year changes the year, so the ID is re-checked for that year.
- Every change is stored in the **Change history** shown in the same panel (when, field, from, to, reason).

**To void an invoice** that should not exist (for example one never issued), tick the confirmation and click **Void invoice**. The record and its ID stay, it shows as ⚫ void, and it drops out of all revenue, project and pipeline totals. Voiding is refused if payments are recorded — use **↩ Reset** first. Use **Restore** in the same panel to undo.

If the wrong invoice was already **sent to the client**, issue a **Credit Note** and a new invoice instead (see *How to Issue a Credit Note*); editing is for making the app match what was really issued.

---

### How to Add a New Client and Project

**Option A — Add New Project page (recommended for new engagements):**
1. Go to **3. Add New Project**.
2. In **Section 1 — Client**, toggle to **Create new client** and fill in: name, billing name, client code, VAT number, client type, and country.
3. In **Section 2 — Project**, fill in: project name, description, VAT %, template, and status.
4. In **Section 3 — Project Codes**, enter at least one billing code row (suffix, budget, status). Click **+ Add row** for additional codes.
5. Click **Import to Database** — creates only missing records (safe to re-run).

**Option B — Clients & Projects page (for editing existing data):**
1. Go to **2. Clients & Projects**.
2. Use the **Clients tab** to add or edit client details.
3. Use the **Projects tab** to add or edit projects within a client.

---

### How to Add a Project Code to an Existing Project

1. Go to **4. Project Codes**.
2. Select the **client** and **project**.
3. Fill in the **suffix**, budget, optional date range, and status.
4. Click **Add Project Code**.

**To reuse a suffix that was used on a previous project:**
1. Create the new code with the same suffix.
2. Set **Date Start** (YYYY-MM-DD) to the first period this code should apply to.
3. Time entries on or after that date route to the new project automatically; earlier entries stay with the original.

---

### How to Add a Prospect to the Pipeline

1. Go to **5. Pipeline / CRM**.
2. Click **➕ Add Prospect** to expand the form.
3. Fill in: **Company name** (required), opportunity name, description, country, stage, budget min/est/max, and probability %.
4. Click **Add Prospect** — the entry appears in the pipeline table immediately.
5. Edit stage, budgets, probability, and notes at any time using the inline table and **Save changes**.

---

### How to Convert a Prospect to a Project (When Won)

1. Go to **5. Pipeline / CRM**.
2. Scroll to **Prospect Actions** at the bottom.
3. Select the prospect from the dropdown.
4. Click **Convert to Project →** — the app navigates to **3. Add New Project** with the company name, opportunity name, and description pre-filled.
5. Complete the remaining fields: client code, VAT, client type, project codes, etc.
6. Click **Import to Database** — the pipeline entry is automatically linked to the new project and its stage advances to Active.

---

### How to Set Up a Recurring Fee

1. Go to **7. Project Overview**.
2. Find the project and expand the relevant **project code**.
3. Scroll to the **Recurring Fees** sub-section.
4. In the **Add Fee** tab, fill in: description, base fee amount, fee type (Fixed / Indexed), frequency, coverage start date, billing type, and any split details for third-party fees.
5. Click **Add Recurring Fee** — occurrences are generated automatically for the next 3 years (or to the expected end date).
6. To edit the fee later, use the **Edit Fee** tab. To adjust individual occurrence amounts (e.g. after indexation), use the **Edit Occurrences** tab.

---

### How to Invoice a Recurring Fee Occurrence

**One click from a reminder (fastest):**
1. On the **Revenue Dashboard** (billing reminders) or on **12. Recurring Fees** (each pending occurrence of a "we bill" fee), click **Invoice this →**.
2. **Generate Invoice** opens with the project selected, the occurrence linked and the amount pre-filled.
3. Check the date and ID, then click **Generate Invoice**. The occurrence is marked invoiced automatically.

**Via Generate Invoice (recommended):**
1. Go to **Generate Invoice**.
2. Select the client and project.
3. The **Link to recurring fee occurrence** selectbox (if shown) lists pending we-bill occurrences. Select the one to invoice — the amount pre-fills.
4. Adjust the date and other fields as needed, then click **Generate Invoice**.
5. The occurrence is automatically marked as invoiced.

**Past periods already issued and paid (no invoice details needed):**
1. In the **Action Centre** (Recurring invoices section) or on **12. Recurring Fees** (per fee), pick the past periods and click **Mark issued and paid (user input)**.
2. The reminder clears. No invoice is linked and no revenue is recorded, so those amounts do not count as invoiced.
3. To undo, use **Undo (back to pending)** on 12. Recurring Fees (for example before linking a real invoice).

**Manually (if already invoiced outside the app):**
1. Go to **12. Recurring Fees**.
2. Find the fee and expand it.
3. In the **Mark as invoiced manually** section, select the occurrence and the existing invoice (from the dropdown) it was billed on.
4. Click **Mark Invoiced**.

---

### How to Import Monthly Time Charges

1. In the billing system, run the **Charges By Employee Report** and export it as CSV (settings below).
2. Go to **9. Time Tracking → Import tab**.
3. Upload the CSV file — unmatched codes are shown for review before import.
4. If rows already exist (same period/employee/code) with **different figures** (e.g. the billing system revised a past month), a comparison table shows existing vs new values. By default the existing record is kept and the new one skipped; tick **Replace** on a row (or **Select all for replacement**) to overwrite it. Identical duplicates are skipped silently.
5. Click **Confirm Import** to load entries.
5. Check the **Rollup tab** to verify the imported amounts per project and code.

---

### How to Prepare the Annual Billing Basis

**Auto (from imported time entries):**
1. Go to **13. Billing Basis**.
2. Select the **Financial Year** and filter by **Consultant Team** (defaults to Local).
3. Click **Load from Time Tracking** — preview table and monthly rate breakdown appear.
4. Review the **Avg Annual Rate** pre-filled from the weighted average of NonZ Rate across all periods. Edit if needed — this rate is used for the Productivity Bonus % calculation.
5. Enter a **Hourly Rate (reference)** if different from the avg rate.
6. Click **Save Auto Basis**.

**Manual entry:**
1. Go to **13. Billing Basis → Manual Entry tab**.
2. Fill in billing amounts for each consultant: Billed, Capped Paid Prebill, Capped Unpaid Prebill, Charged Off, Paid, Unbilled.
3. Enter **Avg Annual Rate €/hr** (from the Auto tab monthly breakdown, or from an external source) and **Hourly Rate (reference)**.
4. The computed summary updates live — verify Grand Total, Basis for Bonus, and Productivity Bonus %.
5. Click **Save Manual Basis**.

**If both sources are saved:**
1. Go to **Saved Basis tab** → scroll to the source selector at the bottom.
2. For each consultant with dual entries, choose which source to use and click **Save preferences**.
3. The ✓ indicator updates to confirm which source is Active for Review.

---

### How to Run the Annual Review for a Consultant

1. Complete the billing basis first (see above). The review reads from the saved basis automatically.
2. Go to **13. Billing Basis → Saved Basis tab** and confirm the correct source has ✓ for the consultant.
3. Go to **14. Consultant Profiles**. Select the consultant and confirm the profile is up to date (employment date, status, level, tools).
4. In the **Salary History tab**, add or edit the year record: starting salary (auto-carried from prior year), exams passed, discretionary raise, objective bonus %, proposed rate.
5. Go to **15. Annual Review**. Select the consultant and review year.
6. **Section 1 — Compensation**: review the auto-computed productivity bonus %, adjust inputs if needed, click **Save Compensation**.
7. **Section 2 — Performance Scores**: enter scores 1.0–4.0 for each item across the three groups. Click **Save All Scores**.
8. **Section 3 — Summary**: review the formatted summary card. Click **Export Review to Excel** if needed.

---

### How to Generate the ICEE Feedback Form

1. Complete Section 1 (Compensation) and Section 2 (Scores) for the consultant on **15. Annual Review** first.
2. Expand **Section 4 — Feedback Form Export**.
3. In **Sub-section A**, review the project breakdown auto-filled from time entries:
   - Adjust **Colleagues involved** and **Teams involved** fields if needed.
   - Set each project row to **Include**, **Aggregate**, or **Exclude**.
4. In **Sub-section B**, fill in Assessment Comments and Development Ideas for each performance area.
5. In **Sub-section C**, write any general narrative or additional comments.
6. Click **Save & Generate Feedback Form** — the Word document is saved to `exports/` and a Download button appears.

---

### How to Close Out a Project

Use this workflow when a project is finished and you want to ensure the financial record is clean before archiving it.

1. Go to **7. Project Overview**.
2. Scroll down to the **Project Close-out** section (below the Export button).
3. Select the project from the dropdown — any status (Active, On Hold, Completed) can be selected.
4. Review the five metrics: **Budget**, **Time Charges**, **Invoiced**, **Write-offs**, and **Unrecovered Gap**.
   - If the gap is ≤ 0, a green banner confirms the project is fully reconciled — no action needed.
   - If the gap is positive, choose one of the three resolution options below.

**Option A — Add Invoice (full flow):**
- Use when the missing invoice has a real document (PDF/DOCX).
- Click **Open Generate Invoice →** and select the same client and project on that page.
- The new invoice will be reflected in the close-out panel on your next visit.

**Option B — Lump-sum Settlement:**
- Use for quick reconciliation of old projects where paperwork already exists externally.
- In the **Lump-sum Settlement** tab, confirm the amount (pre-filled with the current gap), set the date, adjust the description if needed, and optionally add an internal comment.
- Click **Create Settlement Invoice** — a record is created with `format = Manual` (no PDF generated) and the next sequential invoice number for the year.

**Option C — Write Off Remainder:**
- Use when time charges genuinely exceeded what was billed and you accept the loss.
- In the **Write Off Remainder** tab, confirm the amount (pre-filled with the gap), adjust the reason if needed, and add any notes.
- Click **Record Write-off** — the write-off is added and the gap recalculates to zero.

After any action, the metrics update automatically on the next page reload.

---

### How to Record a Write-off

1. Go to **10. Write-offs → Create tab**.
2. Choose **Project-level** (spread pro-rata across the consultants by billable charges — an allocation preview is shown) or **Ad-hoc** (one specific consultant).
3. Select the project (and code if relevant), enter the amount and a reason, then save.
4. To undo, go to the **Log tab** and use **Reverse** on the entry, giving a reason. Reversed entries drop out of project totals.

---

### How to Record a Receivable Payment

1. Go to **11. Receivables** (only projects with billing arrangement *receivable* appear).
2. Expand the receivable and use **Record Payment** — amount, date, optional note.
3. The outstanding balance updates; it is overdue when the due date has passed and a balance remains.
4. To add a new receivable, use **Add Receivable** at the bottom of the page.

---

### How to Back Up Your Data

**One click (recommended):**
1. Go to **16. Data Tables** and find the **Backup** section.
2. Click **Backup now** (tick *Include generated invoice files* if you want `exports/` too).
3. A dated folder such as `backups/2026-11-12_143559/` is created containing `invoiceapp.db` and (optionally) `exports/`. The page reports its size and whether the database passed an integrity check.

What it does: takes a consistent snapshot of the live database using SQLite's own backup method (safe even while the app is running — a plain file copy could catch a half-written file), copies the invoice files, and keeps only the newest 30 backups. It never changes your live data.

**To restore:** close the app, copy `invoiceapp.db` from the chosen backup folder over `data/invoiceapp.db`, and restart. There is deliberately no restore button.

**Where backups go:** `backups/` in the app folder by default (not committed to git). Because the app folder is inside Dropbox, set `backup_dir = "C:/some/folder"` in `.streamlit/secrets.toml` to keep backups outside Dropbox and avoid sync conflicts on the live database.

**Manual alternative:** copy `data/invoiceapp.db` (the complete database) and the `exports/` folder.

---

### How to Fix a Data Error Directly

For corrections not covered by the UI (wrong invoice number, duplicate row, typo in a name):
1. Download **DB Browser for SQLite** from [sqlitebrowser.org](https://sqlitebrowser.org/dl/) — free Windows installer.
2. Go to **16. Data Tables** in the app and note the full database file path shown there.
3. Open the `.db` file in DB Browser → browse to the relevant table → double-click any cell to edit.
4. Click **Write Changes** when done. The app reflects the change immediately on next page load.

---

## Pages

### Home (App.py)

The landing page after sign-in. Use the **left sidebar** to navigate between pages. All pages are listed in the sidebar at all times, grouped by section.

**Sign in:** Enter your username and password. Your browser's saved-password feature will auto-complete these once you save them the first time.

---

### 18. How to Use

A brief in-app orientation page with page summaries, a "Where to go for each edit" quick-reference table, and step-by-step How To guides for all major activities.

---

### Action Centre

**What it does:** The landing page after sign-in. It answers "what needs my attention today?" in one place, with a count for each item and a section that opens automatically when something is waiting.

| Section | Shows | Action |
|---|---|---|
| Overdue invoices | Outstanding or part-paid invoices older than the threshold (default 30 days from invoice date), with balance due | Link to the Invoice Log to record payment |
| Recurring invoices to raise | "We bill" fee occurrences that are overdue or due within 30 days | **Invoice this →** opens Generate Invoice pre-filled; **Mark issued and paid (user input)** clears past items already billed and paid |
| Overdue receivables | Inter-office receivables past their due date with a balance | Link to Receivables |
| Prospects to chase | Prospects whose **next action date** has passed, or that have sat in the Prospect stage longer than the threshold (default 60 days) | Link to Pipeline / CRM |
| Active projects with time charged but not invoiced | Time charges − write-offs − invoiced above the threshold (default €5,000), for active projects we invoice directly (*Managed / billed by* = We invoice) | **Invoice →** opens Generate Invoice; **Write off →** opens Write-offs with the project selected |

The **Settings** expander at the top changes the three thresholds for your current browser session. A green "Nothing needs attention" message appears when all lists are empty.

---

### Generate Invoice

**What it does:** Fills a Word template with invoice details, saves it to the `exports/` folder, and offers a download button. Also supports Credit Notes.

**Step-by-step:**

1. **Document type** — toggle between **Invoice** (default) and **Credit Note**. Credit notes store a negative amount and are used to negate or partially reverse a previous invoice.
2. *(Credit Notes only)* Optionally enter the original **Invoice No being credited** — this is a reference field only; it appears as a caption in the Invoice Log.
3. **Select a client** — address and VAT number auto-fill.
4. **Select a project** — description, VAT %, and template auto-fill. Tick **Include completed projects** to see Active, On Hold, and Completed projects.
5. *(Optional — recurring projects)* If the selected project has pending **we-bill** recurring fee occurrences, a **Link to recurring fee occurrence** selectbox appears above the form. Selecting an occurrence pre-fills the invoice amount and, after the invoice is saved, automatically marks that occurrence as invoiced. Leave blank for a standalone invoice.
6. Enter the **invoice date**, **amount (net, always positive)**, and confirm the **Invoice ID** (sequential counter, auto-suggested). The **Invoice No** shown on the document is formatted as `ID/YYYY` (e.g. `12/2026`).
7. *(Optional)* Expand **Project Code Allocation** to manually split the net amount across project codes. If you leave all at 0, the system allocates automatically using each code's budget as the weight (equal split if all budgets are zero).
8. *(Optional)* Expand **Advanced** to choose PDF vs DOCX, and add expense lines.
9. Click **Generate Invoice**.

**Start from — three ways to pick the project:** *Client → Project* (classic), *Project → Client*, and **Quick search**. Quick search gives one searchable "Client — Project" box (click and type part of either name), buttons for your **5 most recently invoiced projects**, and collapses the auto-filled details (address, VAT %, template, description, comment) into one expander — open it only when something needs changing. All three modes produce identical invoices.

**Duplicate protection:** if the Invoice ID is already used by another invoice in that year, a red message shows the next free ID and **Generate Invoice** is blocked.

**What happens when you click Generate Invoice:**
- The DB record is saved immediately (credit notes are stored with a negative amount).
- The filled DOCX (and PDF if selected) is written to `exports/` permanently (e.g. `exports/2026_12-2026_ClientName_Invoice.docx`).
- A **Download** button appears — this is a convenience copy. The file already exists in `exports/` even if you do not click Download.

**Tips:**
- The Invoice ID is auto-incremented per year and shared between invoices and credit notes. You can edit it if needed.
- If PDF conversion fails (requires Microsoft Word or LibreOffice to be installed), switch to DOCX in the Advanced section.

---

### 1. Invoice Log

**What it does:** Shows all recorded invoices and credit notes with sorting, filters, payment tracking, and per-row file download. A second tab lets you bulk-upload historical invoices.

#### Log tab

**Sorting:** Use the **Sort by** selectbox (Date, Invoice ID, Amount, Client, Status, Type) and **Direction** radio (Ascending / Descending) above the table.

**Filters:**

| Filter | Behaviour |
|--------|-----------|
| Year | Shows only invoices from that year |
| Client | Shows only invoices for that client |
| Project | Shows only invoices for that project |
| Status | `outstanding` / `paid` / `partial` / All |
| Search | Matches invoice number or project name |

**Summary strip:** Shows count, net total, gross total, and **actual outstanding balance** (accounting for partial payments).

**Columns:** Date · Invoice ID · Inv No (`ID/YYYY`) · Type (📄 Invoice / 🔄 Credit Note) · Client · Project · Net € · VAT € · Status · Balance € · File · Action

- **Type** — 📄 for invoices, 🔄 for credit notes. Credit note rows show a caption with the referenced original invoice number.
- **Status** — colour-coded badge: 🔴 outstanding · 🟢 paid · 🟡 partial · ⚫ void.
- **Balance €** — gross amount minus payments received. Shows `—` for legacy paid records with no individual payment rows; `€0` for fully paid invoices with payment records.
- **Payment history** — individual payment receipts shown as captions below each row (date, amount, optional note).
- **Action buttons:**
  - **✓ Pay** — record a full payment for the remaining balance (today's date, no note).
  - **± Part.** — toggle an inline form to record a partial payment with amount, date, and optional note. Multiple partial payments can be recorded; each appears in the history.
  - **✏️ Edit / void** — correct the record, replace its file with the formally issued document, or void it. All changes are kept in a change history. See *How to Correct an Invoice*.
  - **↩ Reset** — shown for paid/partial invoices. Clears all payment records and reverts the invoice to Outstanding.
- **File column** — click the PDF/DOCX button to download from your local disk. Shows "—" if the file was moved.

**Export to Excel:** Downloads all visible rows including Type, Related Invoice No, Paid (€), Balance (€), Status, and Paid Date columns.

#### Bulk Upload tab

Use this when you need to load several historical invoices at once.

1. Click **Download blank template** to get a pre-filled Excel file with all columns and reference sheets.
2. Fill in the `Invoices` sheet (one row per invoice). `client_id` must match the Client Reference sheet. The template includes **Type** (Invoice / Credit Note) and **Related Invoice No** columns.
3. Upload the completed file — the app shows a preview row count.
4. Click **Import invoices**. Duplicates (same Invoice No + Year) are skipped automatically.

---

### 2. Clients & Projects

**What it does:** Manages client and project master data.

**Client section (Clients tab):**
- A summary table shows all clients with columns: Name, Code, Type (🟢 managed / 🔵 external / ⚪ internal), Country, Name for invoices, total projects, active projects, and active codes.
- Filters: name search, client type (managed / external / internal), country.
- **Add new client** expander: name, billing name, client code, country, VAT number, client type.
- **Edit / delete a client** expander: select a client from a dropdown then edit its fields. Deletion is blocked if invoices are linked.

**Project section (Projects tab):**
- Filter by client, status, client type, and country.
- Totals bar shows aggregate Budget, Billable, Write-offs, and Invoiced for the filtered view.
- **Managed / billed by** (add and edit forms, and a *Billed by* column): *We invoice*, *Other office (we receive a transfer)* or *Internal (not billed)*. Other offices' projects (client code not starting 0478) are not invoiced by us, so set them to *Other office*; they then stay out of the Action Centre's unbilled list. The suggestion comes from the client-code prefix and the office name is shown.
- Recurring fee amount, frequency and dates are not project fields: a link under the edit form leads to Project Overview → Recurring Fees (or to Project Codes if the project has no code yet).
- Each project expander shows: description, VAT %, template, status, start date, budget breakdown by project code (including date ranges), and a billing summary (billable charges, invoiced, write-offs).
- **Setting a project to Completed** automatically closes all its active project codes (sets status = Completed, date_end = today) and shows a confirmation message with the count of codes closed.
- **Admin: sync completed project budgets** expander — click to auto-set zero-budget codes for Completed projects. The invoiced total for each completed project is divided equally across its codes. Useful when project codes were created without budgets and you want the budget to reflect actual invoiced amounts.

---

### 3. Add New Project

**What it does:** A single flat form that creates a client (if new), a project, and any number of project codes in one step.

**Sections:**

1. **Client** — select an existing client or toggle to **Create new client**. If creating new, fill in: name, billing name, client code, VAT number, **Client Type** (managed / external / internal), and Country. If a client with the same name already exists, the existing record is reused and no duplicate is created.
2. **Project** — name, description, VAT %, invoice template, status, and **Managed / billed by** (suggested from the client code).
3. **Project Codes** — a row-per-code table. Use **+ Add row** / **− Remove last row** to adjust. For each row: suffix, name, budget, Date Start, Date End, and status. Project codes are **optional for external and internal clients** (overhead / non-billable); at least one code is required for managed clients.

**Click Import to Database** — the app creates only what is missing. It is safe to run multiple times; no duplicates are created.

**When to use instead of 2. Clients & Projects:** Use **3. Add New Project** when you are setting up an entirely new engagement, or when converting a pipeline prospect to a live project. Use **2. Clients & Projects** when you need to edit an existing client or project's details.

---

### 4. Project Codes

**What it does:** Manages billing codes (client suffix) for each project. Each code has its own budget, date range, and status.

The `client_code` portion (e.g. `0478EUR30`) is set automatically from the client record — you only need to enter the suffix (e.g. `07`). Together they form the full billing code (e.g. `0478EUR30-07`) used to match imported time entries.

**To add a code:** Select client → project → fill in suffix, budget, and status.

**Reusing a suffix across projects:** The same suffix can be used on a different project at a later time. Set **Date Start** (YYYY-MM-DD) on the new code to mark when this project takes over. Time entries are routed automatically: entries whose period falls before the Date Start belong to the original project; entries on or after belong to the new one. Leave Date End blank for open-ended codes.

**Per-code metrics shown:** budget, billable charges, write-offs, remaining budget.

---

### 5. Pipeline / CRM

**What it does:** Tracks prospects and active business opportunities from first contact through to a live project. Prospects can be added with minimal information — no client record or project setup is required until the engagement is won.

#### Adding Prospects

Click **➕ Add Prospect** to expand the form at the top of the page. Fields:
- **Company name** (required)
- **Opportunity name** — the project or engagement name
- **Description** — free-text notes on the opportunity
- **Country**, **Stage** (Prospect / Active / On Hold / Completed / Lost)
- **Prospect step** (optional): Lead / Proposal sent / Negotiation — where the prospect is while still in the Prospect stage
- **Expected close**, **Next action** and **Next action date** — your follow-up commitment
- **Budget Min / Est / Max (€)** — range of expected contract value
- **Probability %** — likelihood of winning

Click **Add Prospect** — the entry appears in the pipeline table immediately and contributes to the probability-weighted forecast.

#### Summary and Forecast

**Summary strip:** Count and total value per stage (Prospect / Active / On Hold / Completed / Lost).

**Prospect funnel:** one tile per prospect step (Lead, Proposal sent, Negotiation, and prospects with no step yet) showing the number of prospects and their probability-weighted estimated budget. Only prospects still in the Prospect stage are counted.

**Probability-weighted forecast** (shown when at least one entry has budget fields set):
- Weighted Min, Weighted Est, Weighted Max = budget × probability, summed across all filtered entries. **Lost** entries are excluded.

#### Inline Editing Table

All pipeline entries — both standalone prospects and linked project entries — appear in a single editable grid. You can edit directly:
- **Stage** (dropdown: Prospect / Active / On Hold / Completed / Lost)
- **Step**, **Expected close**, **Next action**, **Next action date**, **Lost reason** (prospects only; dates as YYYY-MM-DD)
- **Value (€)**, **Min (€)**, **Est (€)**, **Max (€)**
- **Prob %** (0–100)
- **Notes**, **Opp. Country**

Click **Save changes** to persist all edits in one go. Live subtotals for the filtered view are shown below the table.

The read-only **Flag** column warns about prospects that need chasing: **⏰ action overdue** (the next action date has passed) or **💤 N days in stage** (more than 60 days in the Prospect stage).

**Filters:** Stage, Client / Company, Opportunity Country, Client Country, Client Type.

The **Prospect?** column (read-only checkbox) indicates whether a row is a standalone prospect (✓) or a project-linked entry.

#### Prospect Actions

When at least one standalone prospect exists, a **Prospect Actions** section appears at the bottom of the page.

**Convert to Project →**
1. Select the prospect from the dropdown.
2. Click **Convert to Project →** — the app navigates to **3. Add New Project** with the company name, opportunity name, and description pre-filled.
3. Complete the remaining details (client code, VAT, project codes, etc.) and click **Import to Database**.
4. The pipeline entry is automatically linked to the new project and its stage advances to Active if it was previously Prospect.

**Mark as Lost**
- On the *Convert / Lost / Delete* tab, give a reason and click **Mark as Lost**. The record, its step and its activity log are kept, a "Marked Lost" note is added, and it drops out of the forecast and the Action Centre. Prefer this to deleting.

**🗑 Delete Prospect**
- Permanently removes the selected prospect entry. This only works for standalone prospects — linked project entries cannot be deleted here.

---

### 6. Pipeline Financial

**What it does:** A financial overview dashboard anchored to pipeline and project-level data.

Shows:
- Budget vs billed charges vs invoiced amounts by pipeline stage.
- Probability-weighted revenue forecast by client and consultant group.
- Stage distribution summary.

Read-only. Use **5. Pipeline / CRM** to update pipeline entries.

---

### 7. Project Overview

**What it does:** Full project-level financial summary across all clients.

**Columns:** Client | Type | Project | Source | Codes | Budget (€) | Billable (€) | Write-offs (€) | Net (€) | Invoiced (€) | Remaining (€) | Status

**Project Source** is derived from the client code prefix:
- `0478` → CY (Cyprus)
- `0009` → NotBillable
- Other → Other

**Filters (6 multiselects):**

| Filter | Behaviour |
|--------|-----------|
| Client | Show only selected clients |
| Status | Default: Active only; add On Hold / Completed as needed |
| Source / Office | Filter by derived source (CY / NotBillable / Other) |
| Type | Filter by client type (managed / external / internal) |
| Consultant Team | Show only projects where at least one consultant in the selected team has billed hours |
| Consultant | Show only projects where the selected consultant has billed hours |

**Sorting:** Click any column header. Amount columns sort numerically (not lexicographically) — billable totals sort correctly regardless of magnitude.

**Subtotals:** A **TOTAL** row is appended at the bottom of the main table and each sub-table, aggregating all visible amounts with comma thousands separators.

**Recurring filter:** A radio at the top of the filter bar lets you show **All** projects (default), **Recurring only** (projects with at least one active recurring fee), or **Non-recurring only**.

**Budget column:** For recurring projects, Budget shows the sum of occurrence amounts for the current calendar year (live, from the `recurring_fee_occurrences` table) rather than the static code budget. For non-recurring projects, Budget shows the sum of project code budgets.

**Year-by-Year view:** Expands under each project. A **Sections to show** multiselect controls which columns are included. Available: Invoiced (€), Time Charges (€), Budget — Recurring (€), Paid (€), Write-offs (€). Each section is a per-year column set with a TOTAL column and TOTAL row.

**Recurring Fees section:** Within each project code's expander, a **Recurring Fees** sub-section shows all defined recurring fees. Tabs: **Add Fee** (create a new recurring fee for the code), **Edit Fee** (update frequency, amount, dates, billing type), **Edit Occurrences** (inline mini-forms to adjust the amount/split on individual pending occurrences), **Move Fee** (move the fee and its periods to another project code, e.g. if it was set up on the wrong project), **Cancel Fee** (deactivate the fee).

**Project Close-out section:** Below the Recurring Fees section. Select any non-internal project (any status) to see a reconciliation summary: Budget, Time Charges, Invoiced (net), Write-offs, and Unrecovered Gap. Three tabs for resolution:
- **Add Invoice (full flow)** — links to the Generate Invoice page for a full document workflow.
- **Lump-sum Settlement** — creates a manual invoice record without generating a PDF (amount, date, description, comment; invoice number auto-assigned).
- **Write Off Remainder** — creates a project-level write-off (amount pre-filled with the gap; reason editable; no consultant allocation required).

A green "fully reconciled" banner appears when the gap reaches zero or below.

**Export to Excel:** Downloads all visible rows.

---

### 8. Revenue Dashboard

**What it does:** High-level financial overview of invoiced revenue.

- **Billing reminders** (top of page): a red banner for overdue recurring invoices and an amber one for those due within 60 days, with an expander listing each (client, project, code, due date, amount). Use **Generate Invoice** to bill them.
- **Year selector** and three cascading filters — Client Type → Country → Client; each one narrows the options of the next.
- **YTD metrics:** Net, VAT and Gross revenue for the selected year versus the same months of the prior year (with % change), plus total **Outstanding** (gross balance due on open and part-paid invoices across all years).
- **Monthly Revenue** bar chart (net vs gross) and **Revenue by Client** bar chart.
- **VAT summary** table by month with a totals row.
- **Inter-office revenue** (receivable projects) and **Receivables aging** (0–30, 31–60, 61–90, 90+ days) for outstanding invoices.

---

### 9. Time Tracking

**What it does:** Imports monthly time-charge reports and provides rollup views.

**Source report — Charges By Employee Report (billing system):**

![Charges By Employee Report setup](images/charges_by_employee_report_setup.png)

| Setting | Value |
|---------|-------|
| Charges by | Employee, Client – YTD Summary |
| Period | The month being exported (e.g. 07/2026) |
| Selection | ALL (not a single Employee or Staff Group) |
| Include outside employee time | Ticked |
| Include '009' client codes | Ticked |
| Sort by | Employee Name |
| Output format | CSV |

Click **Submit & Open** (or **Submit Only**) to download the CSV. In the extract, **Z** hours/charges are non-billable (internal); `non_z_*` columns are the billable amounts used throughout the app.

**Import tab:**
1. Upload a CSV file in the standard format (see `sample_time_sheet.csv`). Files encoded in UTF-8, UTF-8-BOM, or Windows-1252 (common Excel export encoding) are all handled automatically.
2. Unmatched codes (combinations not in the project codes table) are shown before import.
3. Rows that already exist with different figures are shown side by side (existing vs new); the existing record is kept unless you tick **Replace**.
4. Click **Confirm Import** to load entries. Identical duplicate rows (same period/employee/code) are skipped.

**Entries tab:** Browse imported time entries by client, project, and period. Delete an entire import batch if needed.

**Analysis tab:** Slice billable time charges by client, project, period range, consultant team and consultant, grouped by month, quarter or year. Tables: *By project* (billable, invoiced, **unbilled before write-offs**, **write-offs**, **unbilled after write-offs**), *By period*, *Time detail* (period / person / team / project / code / suffix, exportable to Excel), *Write-offs counted* and *Invoices in the period*. Invoices are bucketed by invoice date (credit notes and cancelled invoices excluded). A write-off is counted only when its **effective date** (set on the Write-offs page) falls within the period range; the table caption shows the amount of write-offs excluded because they are dated outside the range. With no period set, all write-offs are counted. The team/consultant filter applies to time charges only.

**Rollup tab:** Project-level and per-code summary of billable hours, charges, write-offs, and net.

*Filters (6 controls):*

| Control | Description |
|---------|-------------|
| Client Type | Filter by managed / external / internal |
| Country | Filter by client country |
| Client | Filter by specific client (multiselect) |
| Project | Filter by specific project (multiselect) |
| Period From | Earliest period to include (e.g. `202401`) |
| Period To | Latest period to include (e.g. `202412`) |

*View toggle:*
- **By Code (current):** Standard per-code table for the selected project with a TOTAL row.
- **Year-by-Year:** Pivot showing each code as a row and each calendar year as a column, so you can compare across years at a glance. TOTAL column and TOTAL row included.

*Breakdown sections (below the main table, filtered by the same period):*
- **Breakdown by Group:** Billable hours and charges per consultant group (Local / ICEE / Other), with TOTAL row.
- **Breakdown by Consultant:** Group radio at top to filter the list; per-consultant billable hours and charges table with TOTAL row.

**Team Summary tab:** Shows aggregate hours and charges across all projects and periods.

*Three sub-sections:*
- **By Consultant:** Each consultant's total billable hours and charges, grouped by consultant group, with a TOTAL row. Group radio at top to pre-filter.
- **By Consultant & Project:** Same as By Consultant but drills one level deeper — each consultant row expands to show the individual projects they billed on, with hours and charges per project. TOTAL row per consultant and overall.
- **Period pivot:** Consultant × period matrix showing billable hours and charges broken down by month.

**Consultant Teams tab:** Assign each consultant to Local, ICEE, or Other. Manage Active / Inactive status for Local consultants.
- **Show team** radio at the top selects which team to view (defaults to Local).
- Only the consultants in the selected group are shown, in alphabetically sorted expanders. The expander title shows the consultant's current status for Local consultants (e.g. `Savva, Konstantinos (Active)`).
- Each expander has three fields: **Group**, **emp_nbr**, and (for Local consultants) **Status** (Active / Inactive).
- Setting a Local consultant to **Inactive** hides them from the Annual Review consultant dropdown. They remain in all other pages and their historical data is unaffected.
- ICEE and Other consultants have no status concept — the Status column is not shown for them.

---

### 10. Write-offs

**What it does:** Records write-offs against projects (reductions in billable amount).

**Create tab:**

- **Project-level:** Allocates the write-off amount pro-rata across all consultants on the project (by their billable charges). An allocation preview is shown before saving.
- **Ad-hoc:** Records a write-off for a specific consultant directly.
- **Effective date:** Every write-off has an effective date (defaults to today) — the date it relates to. Period reports (Time Tracking → Analysis) include a write-off only when this date falls in the range being reviewed. Write-offs that existed before this field was added were given their recording date.

**Log tab:** Shows all write-offs with client/project filters. Reversed write-offs can be shown or hidden. Each active write-off shows its effective date, which can be changed with **Save date**.

---

### 11. Receivables

**What it does:** Manages inter-office income — amounts owed to Milliman Cyprus from other Milliman entities for shared projects.

Receivable projects use `billing_arrangement = receivable` on the project. They have no invoices generated by this app; instead, the agreed split is tracked here and payments are recorded as they arrive.

**Summary strip:** Total expected, total received, outstanding balance, overdue count.

**Filters:** Project selector (multiselect); toggle to show settled receivables.

**Per-receivable expander:** Shows expected amount, due date, type (capped / time-based), outstanding balance, and payment history. Actions:

- **Record Payment** — enter amount, date, and optional note. Each receipt reduces the outstanding balance.
- **Edit** — update the expected amount, due date, cap amount, or notes.

**Add Receivable section** (at the bottom of the page):
1. Select the **project** (only receivable-type projects are shown) — the selector is outside the form to allow dynamic filtering.
2. Optionally select a **project code** and link to a **recurring fee occurrence**.
3. Fill in: description, expected amount, due date, type (capped / time-based), cap amount, notes.
4. Click **Add Receivable**.

---

### 12. Recurring Fees

**What it does:** A cross-project view of all active recurring fees. Use this page to monitor upcoming billing, skip occurrences, and record manual invoicing. To add or edit fees, go to **7. Project Overview**.

**Summary metrics:** Active fee count, overdue occurrences, fees due within 30 days, we-bill vs third-party split.

**Overdue alert:** A red banner appears when any fee has a past-due pending occurrence.

**Filters:** Client (multiselect), Project (multiselect), Billing type (multiselect: We bill client / Third-party bills us).

**Per-fee expander:** Expanded automatically for overdue fees. Shows:
- Metrics: billing type, frequency, base fee, invoiced/pending occurrence counts.
- Split info for third-party fees (split party and our share for the next period).
- Project code, coverage start, expected end, notes.
- **Upcoming (pending):** Next 6 pending occurrences. Each has an editable Amount (€) and Split (€) with a **💾 Save** button and a **Skip** button. A warning caption is shown for past-dated pending occurrences.
- **History:** Last 5 non-pending occurrences (invoiced / skipped) with date, status, and amount. Periods cleared by user input show as *Issued & paid (user input)*.
- **Past periods already issued and paid:** mark past pending periods as issued and paid without an invoice (no revenue recorded), or undo that.
- **Mark as invoiced manually:** Select a pending occurrence and pick the existing invoice (dropdown) it was billed on, to mark it invoiced without going through the Generate Invoice flow. The invoice must already be in the Invoice Log.

**Summary Table:** Below all the expanders, a flat table lists every visible fee with key columns — client, project, description, billing type, frequency, base fee, next due date, next amount, invoiced count, pending count, and expected end.

---

### 13. Billing Basis

**What it does:** Annual billing summary per consultant, used as the basis for productivity-bonus calculation. Two independent sources can be stored per consultant per year — Auto (from imported time entries) and Manual (hand-entered). Only one source is used for the Annual Review; you choose which one explicitly.

**Selectors:** Financial Year and Group (Local / ICEE / Other / All — defaults to Local).

**Tabs:**

- **Auto (from Time Tracking):** Aggregates `non_z_charges` per consultant from imported time entries for the selected year. Write-offs are mapped to the Charged Off column. Click **Load from Time Tracking** to preview.

  The app also computes a **monthly rate breakdown** per consultant — for each billing period: NonZ Hours, NonZ Charges, and the implied NonZ Rate (non_z_charges ÷ non_z_hours). Expand **Monthly rate breakdown** to view this table. The weighted average across all periods gives the **Avg Annual Rate**, which is the fairest billing rate to use for the bonus calculation when a consultant's rate changed during the year.

  Below the preview table, a form lets you set:
  - **Avg Annual Rate €/hr** — pre-filled from the weighted average computed above. Edit if needed. This rate is used for the Productivity Bonus % calculation.
  - **Hourly Rate €/hr (reference)** — your proposed or current rate. Shown on the Rates by Year view but not used for the bonus calculation when Avg Annual Rate is set.

  Click **Save Auto Basis** to persist.

- **Manual Entry:** Spreadsheet-style table matching the bonus template's Sheet5 layout (Billed / Capped Paid Prebill / Capped Unpaid Prebill / Charged Off / Paid / Unbilled). Includes an **Avg Annual Rate €/hr** column — enter the weighted average rate here (obtain it from the Auto tab's monthly breakdown if time entries are available, or enter it manually). A computed summary below shows Grand Total, Basis for Bonus, Equivalent Hours, and Productivity Bonus % live as you type. Click **Save Manual Basis** to persist.

- **Saved Basis:** Read-only view of all saved rows for the year — both sources are shown for consultants who have entries from both.

  *Active for Review indicator:* The **Active for Review** column shows ✓ next to the source that will be used by the Annual Review for each consultant. For consultants with only one saved source, that source is used automatically. For consultants with **both** sources saved, the active source is whichever was last explicitly selected (or defaults to Manual if no explicit choice has been made).

  *Explicit source selection:* At the bottom of the Saved Basis tab, consultants who have both sources saved are listed with a radio button to choose which source to use for the Annual Review. Click **Save preferences** to confirm — the ✓ indicator updates immediately.

  *Group filter:* Radio above the table restricts the display to the selected group.

  *Re-arrange to Show By:* A selectbox with 7 view modes:

  | Mode | Description |
  |------|-------------|
  | By Consultant | Default view — one row per consultant (active source) with all billing columns and derived metrics |
  | By Group | Aggregated per consultant group (Local / ICEE / Other) |
  | By Consultant → Project | Per consultant, broken down by project; uses time-entry amounts |
  | By Project | Aggregated per project across all consultants; uses time-entry amounts |
  | By Project → Group | Per project, broken down by consultant group |
  | By Project → Consultant | Per project, broken down by individual consultant |
  | By Project → Group → Consultant | Full three-level drill-down: project → group → consultant |

  All views include a TOTAL row and comma-separated thousands in all amount columns. Export to Excel available.

**Derived values (computed, not stored):**
- **Grand Total** = sum of all six billing columns.
- **Basis for Bonus** = Grand Total − Charged Off.
- **Effective Rate** = Avg Annual Rate if set (> 0), otherwise Hourly Rate.
- **Equivalent Hours** = Basis for Bonus ÷ Effective Rate.
- **Productivity Bonus %** = `max(Equiv Hrs − 800, 0) / 40 × 1%`.

Using the Avg Annual Rate instead of a fixed Hourly Rate accounts for mid-year billing rate changes and gives a fairer equivalent hours figure — for example, a consultant billed at €100/hr for the first half of the year and €120/hr for the second half would have a weighted Avg Annual Rate of ~€110/hr rather than whichever rate happens to be stored on their profile.

---

### 14. Consultant Profiles

**What it does:** Extended master data and salary history per consultant.

**Selector:** Group radio (Local / ICEE / Other / All — defaults to Local), then individual consultant selectbox.

**Tabs:**

- **Profile:** Employment start date, prior experience (years before Milliman), Milliman professional status, external level, current role, languages, tools, and notes. Years at Milliman and total experience computed and shown automatically.
- **Salary History:** Year-by-year salary chain. Add or edit year records with: starting salary (auto-carried from prior year's updated salary), exams passed, raise per exam, other/discretionary raise, effective date, objective bonus %, bonus paid (historical), and proposed billing rate. A live preview shows Exam Raise, Total Raise, and Updated Salary as you type. Productivity Bonus % is pulled automatically from the saved Billing Basis for that year.

  **Delete a Year Record:** A separate section below the Add/Edit form lets you select a year from a dropdown and permanently delete that salary record. A warning is shown before deletion.

- **Rates by Year:** Side-by-side view of two rates per year:
  - **Proposed Rate for following year (€/hr)** — the rate entered in Salary History, intended as the proposed billing rate for the *next* year.
  - **Billing Basis Rate (€/hr)** — the hourly rate saved on the Billing Basis record for that year (used to convert billing amounts into Equivalent Hours). This is populated when you save a billing basis entry on **13. Billing Basis**.

---

### 15. Annual Review

**What it does:** Per-consultant annual assessment form combining compensation, performance scores, and a formatted review summary.

**Scope:** This page is restricted to **Local + Active** consultants only. To make a consultant visible here, ensure they are in the Local group and have Status = Active in the Consultant Teams tab (**9. Time Tracking**). Inactive Local consultants and all non-Local consultants are excluded.

**Selector:** Consultant selectbox showing all active Local employees.

**Readiness checklist** (top of the page, opens automatically while anything is missing): shows for the selected consultant and year whether time entries are imported (and which months are missing), the billing basis is saved (and which source), the profile is complete, a salary record and proposed rate exist, performance scores are entered (Management is optional), and feedback comments are written. Each missing item links to the page where it is fixed.

**Sections:**

1. **Compensation:** Auto-pulls productivity bonus % from the saved Billing Basis. The bonus uses the **Effective Rate** (Avg Annual Rate if set, otherwise Hourly Rate) to convert the billing basis into equivalent hours, ensuring mid-year rate changes are accounted for. Salary chain computed live (starting salary → exam raise → other raise → updated salary). **Bonus Amount = Starting Salary × Total Bonus %** (the bonus is applied to the pre-raise base salary, not the updated salary after the raise). Proposed billing rate compared to the Billing Basis rate.

2. **Performance Scores:** Three groups scored on a **1–4 scale** (1 = Significant underperformance · 2 = Does not meet expectations · 3 = Meets expectations · 4 = Exceeds expectations):
   - *Professionalism* (7 items: Deliverance assignments, Modelling skills, Problem solving, Reporting skills, Presentations skills, Project management, Innovation)
   - *Management* (6 items — shown for all consultants; set to 0 for non-managers)
   - *Social Skills* (5 items: Managing expectations, Client satisfaction, Teamwork, Developing people, Communication)

   Historical comparison against 3 prior years is shown alongside the current year's scores. Group averages are computed automatically.

3. **Summary:** Formatted review card showing the consultant's full compensation and performance summary. **Export to Excel** downloads a workbook with a Summary sheet and a Performance Scores sheet.

4. **Feedback Form Export:** Generates the ICEE Feedback Form Word document (`.docx`) for the selected consultant and year, saved to `exports/feedback_<Name>_<Year>.docx`.

   **Sub-section A — Project Breakdown:** Auto-filled from time entries for the review year. Internal projects (`0009*` codes and internal client type) are excluded automatically. Each row shows: Client, Project name + description, editable **Colleagues involved** field, editable **Teams involved** field, Hours %, Fees %, and an **Action** selector.

   - **Colleagues involved** — other consultants who billed to the same project in the same year, shown as "Firstname Lastname" names separated by ` | `. Only consultants billing to project codes that belong to the specific project are included. The reviewed consultant's own name is removed automatically.
   - **Teams involved** — the consultant teams (Local / ICEE / Other) corresponding to the colleagues on the project. If multiple colleagues belong to the same team, the team name appears only once. This field is used in the generated Word document instead of individual names, giving a cleaner team-level view.

   Both fields are editable before generating the document.

   *Action selector per row:*
   | Action | Effect in the generated document |
   |--------|----------------------------------|
   | **Include** | Row appears as-is |
   | **Exclude** | Row is dropped entirely (use for non-billable or erroneous entries) |
   | **Aggregate** | Row is merged with all other Aggregate rows into a single **Other Projects** line showing the combined hours % and fees % |

   The default action is **Aggregate** for any project representing less than 2 % of the consultant's total fees for the year, and **Include** for all others. You can override any row manually.

   Decisions are saved to the database and reloaded on subsequent visits.

   **Sub-section B — Assessment Comments & Development Ideas:** One block per performance area showing the computed average score. Two editable text fields per area:
   - *Comments from Feedback Provider* — narrative on performance during the year
   - *Development ideas* — suggested areas for growth

   These are saved to the database and pre-loaded on subsequent visits.

   **Sub-section C — Other Comments:** Free-text narrative for the "Other comments" section of the template (general year summary and expectations for the following year).

   Click **Save & Generate Feedback Form** to persist all comments and decisions and produce the Word document. A download button appears immediately after generation.

---

### 16. Data Tables

**What it does:** Direct view of all underlying database tables for inspection and editing.

Use the tabs to switch between tables. The **"Open DB"** button shows the full path of the database file and opens the containing folder in File Explorer. To edit the DB directly, download [DB Browser for SQLite](https://sqlitebrowser.org/dl/) — it provides a spreadsheet-style interface with no coding required.

---

### 17. Field Definitions

**What it does:** In-app reference page listing all field names and their meanings across every section of the app.

Organised by topic area (Invoices, Projects, Time Tracking, Billing Basis, Annual Review, etc.). Use this page when you encounter an unfamiliar field name or want to confirm the exact meaning of a billing column. No actions available — read-only reference.

## Where to Go for Each Edit

| What you want to do | Where to go |
|---|---|
| Generate an invoice or credit note | **Generate Invoice** |
| See completed projects in the invoice form | **Generate Invoice** → tick *Include completed projects* |
| Record a full payment on an invoice | **1. Invoice Log** → **✓** button on the invoice row |
| Record a partial payment | **1. Invoice Log** → **±** button → enter amount, date, note |
| Clear payments and reset to Outstanding | **1. Invoice Log** → **↩ Reset** button |
| Add a completely new project with client and codes | **3. Add New Project** |
| Add a new external or internal client (no codes needed) | **3. Add New Project** → Create new client → set Client Type |
| Client name / VAT / billing name / type / country | **2. Clients & Projects** → Clients tab → Edit |
| Project description / VAT % / template / status | **2. Clients & Projects** → Projects tab → Edit |
| Project code budget / date range | **4. Project Codes** → expand code → Edit |
| Auto-set budgets for completed projects from invoiced amounts | **2. Clients & Projects** → Projects tab → *Admin: sync completed project budgets* expander |
| Invoice allocation to project codes | **Generate Invoice** → Project Code Allocation expander |
| Add a prospect (no client/project needed) | **5. Pipeline / CRM** → ➕ Add Prospect expander |
| Update pipeline stage / estimated value / probability | **5. Pipeline / CRM** → edit row inline → Save changes |
| Convert a prospect to a live project | **5. Pipeline / CRM** → Prospect Actions → Convert to Project → |
| Delete a standalone prospect | **5. Pipeline / CRM** → Prospect Actions → 🗑 Delete Prospect |
| Add or edit a recurring fee | **7. Project Overview** → project code → Recurring Fees |
| Skip or manually mark a recurring occurrence | **12. Recurring Fees** → expand the fee |
| Mark old recurring periods as issued and paid | **Action Centre** or **12. Recurring Fees** → *Mark issued and paid (user input)* |
| Move a recurring fee to another project | **7. Project Overview** → Recurring Fees → fee → **Move Fee** |
| Change who manages / invoices a project | **2. Clients & Projects** → Edit / delete a project → *Managed / billed by* |
| Record a receivable payment | **11. Receivables** → expand the receivable → Record Payment |
| Consultant team (Local / ICEE / Other) and Active/Inactive | **9. Time Tracking** → Consultant Teams tab |
| Close out a project (verify + settle gap) | **7. Project Overview** → Project Close-out section |
| Write-off reason / reversal | **10. Write-offs** → Log tab → Reverse button |
| Annual billing amounts for bonus calc (auto) | **13. Billing Basis** → Auto tab → Load from Time Tracking → Save |
| Annual billing amounts for bonus calc (manual) | **13. Billing Basis** → Manual Entry tab → fill amounts → Save |
| Choose which billing basis source the Annual Review uses | **13. Billing Basis** → Saved Basis tab → source radio buttons at bottom → Save preferences |
| Consultant employment / experience / tools | **14. Consultant Profiles** → Profile tab |
| Salary record for a specific year | **14. Consultant Profiles** → Salary History tab → Add / Edit Year Record |
| Performance scores for a review year | **15. Annual Review** → Section 2 — Performance Scores |
| Generate the Feedback Form Word document | **15. Annual Review** → Section 4 → Save & Generate Feedback Form |
| Look up what a field name means | **17. Field Definitions** |
| Anything else (direct DB edit) | **16. Data Tables** → Open in DB Browser for SQLite |

**DB Browser for SQLite** is your escape hatch for anything not covered by the UI: rename a project, fix a wrong invoice number, delete a duplicate row, and so on. Open the table, double-click a cell, edit, then click **Write Changes**. Editing the CSV files in `DB_Tbls_Structure/` has **no effect** on the live database — those are export snapshots only.

## Key Concepts

| Term | Meaning |
|---|---|
| **Invoice ID** | Sequential log counter per year (e.g. `12`). Auto-suggested; can be overridden. |
| **Invoice No** | Business reference shown on the document: `ID/YYYY` (e.g. `12/2026`). |
| **Credit Note** | An invoice with a negative amount that negates or partially reverses a previous invoice. Shares the same sequential counter as invoices. |
| **Gross amount** | Net fee + expenses net + VAT on fees + VAT on expenses. This is the total the client owes. |
| **Balance** | Gross amount minus payments received. Zero once fully paid. |
| **Pro-rata allocation** | When no manual split is entered, the invoice net is distributed across project codes in proportion to their budgets. |
| **managed client** | Standard client with full project tracking, budgets, and invoices. |
| **external client** | Client outside normal managed scope — tracked at a basic level; project codes optional. |
| **internal client** | Non-billable overhead codes (e.g. internal projects, admin time). |
| **Local team** | The Cyprus local team. Default filter on Billing Basis, Consultant Profiles, and Annual Review pages. |
| **Prospect** | A pipeline entry with no linked client or project — added with minimal info when an engagement is not yet won. Converted to a project when won. |
| **Billing arrangement** | Shown as *Managed / billed by*: `local` / We invoice, `receivable` / Other office (another Milliman entity bills; we receive a transfer) or `internal` (overhead, excluded from revenue). |
| **Recurring fee** | A fee attached to a project code that generates dated occurrences (monthly to annual), optionally indexed each year. |
| **Active for Review** | The billing basis source (Auto or Manual) designated for use in the Annual Review for a given consultant and year. Set in the Saved Basis tab on **13. Billing Basis**. |
| **Avg Annual Rate** | Weighted average billing rate for the year: SUM(non_z_charges) / SUM(non_z_hours). Used for the Productivity Bonus % calculation in preference to Hourly Rate. |
| **Hourly Rate** | A reference/proposed billing rate stored on the billing basis record. Used for the bonus only when Avg Annual Rate is not set. |
| **Effective Rate** | The rate used in the bonus calculation: Avg Annual Rate if set (> 0), otherwise Hourly Rate. |
| **Colleagues involved** | Other consultants who billed to the same project codes in the same year ("Firstname Lastname"). Used in Section 4A of the Annual Review. |
| **Teams involved** | The consultant teams (Local / ICEE / Other) of the colleagues on a project, deduplicated. Used in the Word Feedback Form. |

## Frequently Asked Questions

**Where are generated invoice files stored?**
In the `exports/` subfolder of the repo, e.g. `C:\...\InvoiceApp\exports\`. Files are named `YEAR_ID-YYYY_CLIENTNAME_Invoice.docx` (e.g. `2026_12-2026_ERGO_Invoice.docx`). Note: the `/` in the Invoice No is replaced with `-` in the filename to avoid OS path separator issues.

**Where is the database?**
At `data/invoiceapp.db` relative to the repo root. See TECHNICAL.md for details on how to open and edit it directly.

**PDF generation fails — what do I do?**
PDF conversion requires Microsoft Word (via the `docx2pdf` library) or LibreOffice installed on the machine. If neither is available, select DOCX format in the Advanced section on the Generate Invoice page.

**How do I back up my data?**
Go to **16. Data Tables → Backup → Backup now**. It saves a dated copy of the database (and optionally `exports/`) and keeps the newest 30. See *How to Back Up Your Data*.

**Can I reuse a client suffix for a new project?**
Yes — set a **Date Start** on the new project code (YYYY-MM-DD). Time entries whose period falls on or after that date are automatically routed to the new project; earlier entries stay with the original. Leave Date End blank on both codes unless you want an explicit end date. Only one code per suffix may have a blank Date Start (the original first use).

**How do I record a partial payment on an invoice?**
In **1. Invoice Log**, click the **± Part.** button on the invoice row to open an inline form. Enter the amount received, the date, and an optional note. Click **Record Payment**. The invoice status changes to Partial, and the Balance € column updates to show the remaining amount. Repeat for subsequent receipts. Click **↩ Reset** to clear all payment records and revert to Outstanding.

**How do I issue a Credit Note?**
On **Generate Invoice**, toggle **Document type** to Credit Note. Enter the net amount as a positive number (it is stored as negative automatically). Optionally enter the original Invoice No being credited. Click Generate. The credit note appears in the Invoice Log with a 🔄 icon and the referenced invoice number shown as a caption.

**What do the client types mean?**
- **managed** — standard consulting clients with full project tracking, budgets, and invoices.
- **external** — clients outside the normal managed scope; tracked at a basic level; project codes optional.
- **internal** — non-billable overhead codes (e.g. internal projects, admin time). Project codes optional.

**How do I add a prospect to the pipeline without creating a client or project first?**
Go to **5. Pipeline / CRM** and click **➕ Add Prospect** at the top of the page. Fill in company name (required), opportunity name, description, country, stage, budgets, and probability. No client record, project, or billing codes are needed — these are created later when the prospect converts to a live engagement.

**How do I convert a pipeline prospect to a live project?**
In the **Prospect Actions** section at the bottom of **5. Pipeline / CRM**, select the prospect and click **Convert to Project →**. The app navigates to **3. Add New Project** with the company name, opportunity name, and description pre-filled. Complete the remaining fields and click **Import to Database** — the pipeline entry links back to the new project automatically and advances to Active stage.

**Why can't I see a consultant in the Billing Basis or Consultant Profiles page?**
These pages default to the Local group filter. Use the Group radio at the top to switch to ICEE, Other, or All.

**Why is a consultant missing from the Annual Review page?**
The Annual Review only shows **Local + Active** consultants. Check two things: (1) the consultant is in the **Local** group, and (2) their **Status** is **Active**. Both are set in **9. Time Tracking** → Consultant Teams tab. Open the consultant's expander and confirm Group = Local and Status = Active, then Save.

**How do I mark a consultant as inactive without losing their data?**
In **9. Time Tracking** → Consultant Teams tab, select the Local view, open the consultant's expander, change Status to **Inactive**, and click Save. Their data, time entries, billing history, and scores are fully preserved — they simply no longer appear in the Annual Review consultant dropdown.

**Time-charge CSV import fails with a Unicode error — what do I do?**
The importer automatically tries UTF-8, UTF-8-BOM, Windows-1252, and Latin-1 encodings in sequence. If your file was exported from Excel on Windows (common for files containing special characters such as en-dashes), it is likely Windows-1252 and will be handled automatically. If the import still fails, open the file in Excel and re-save it as CSV UTF-8.

**What is the Avg Annual Rate and how is it different from Hourly Rate?**
The **Avg Annual Rate** is the weighted average billing rate across all periods in the year, computed as `SUM(non_z_charges) / SUM(non_z_hours)` from time entries. It accurately reflects the true effective rate when a consultant's billing rate changed mid-year. The **Hourly Rate** is a single reference figure — usually the current or proposed rate — stored for display on the Rates by Year view. The Productivity Bonus % calculation uses the Avg Annual Rate when it is set (> 0), falling back to Hourly Rate otherwise.

**The Project Overview sort on amount columns doesn't seem to work correctly — is that fixed?**
Yes. Amount columns are stored as numbers internally and displayed with comma thousands separators. Clicking a column header sorts numerically (e.g. 86,541 → 70,000 → 3,168), not lexicographically.

**Where do the Billing Basis "By Project" view amounts come from?**
The `billing_basis` table stores amounts at the consultant level, not per project. For all project-centric view modes (By Project and below), the app uses time-entry charges aggregated per project. This is noted in the UI. The consultant-level modes (By Consultant, By Group) use the saved Billing Basis amounts.

**How does the Feedback Form Export work, and where is the file saved?**
Section 4 on **15. Annual Review** fills the ICEE Feedback Form Word template with data from the app: profile details, time entries for the year (for the project breakdown), saved performance scores (group averages), and the comments/development ideas you enter. The file is saved permanently to `exports/feedback_<Name>_<Year>.docx` and a download button is offered immediately. Comments and development ideas are also persisted in the database so they reload on the next visit.

**The Colleagues column in the Feedback Form shows too many names — can I edit it?**
Yes. Section 4A shows all other consultants who billed to the same project in the same year. The app filters strictly: only consultants billing to project codes that actually belong to the specific project are included — consultants billing to the same client code under a different project are excluded. Names are shown as "Firstname Lastname", deduplicated, and the reviewed consultant's own name is removed automatically. The field is still editable before you click Save & Generate — trim or rewrite it as needed.

**What is the "Teams involved" column in Section 4A?**
Alongside the Colleagues involved column, each project row also shows the consultant teams (Local / ICEE / Other) of the colleagues on that project. If three ICEE consultants worked on the project, "ICEE" appears only once. This field is what gets written into the generated Word document — the Feedback Form template shows teams rather than individual names, which is cleaner and more appropriate for the document. The Teams field is editable before generating.

**Which billing basis source does the Annual Review use — Auto or Manual?**
For consultants with only one saved source, that source is used automatically. For consultants with both sources saved, the Annual Review uses whichever source is marked **Active for Review** (shown with a ✓ in the Saved Basis tab). You set this explicitly at the bottom of the Saved Basis tab using the source radio buttons for each consultant with dual entries. Without an explicit selection, Manual is preferred over Auto. Always check the ✓ indicator before running an Annual Review for a consultant.

**What is the difference between "Include", "Aggregate", and "Exclude" in Section 4A?**
These control how each project row appears in the generated Feedback Form document. **Include** keeps the row as-is. **Exclude** drops it entirely (use for internal overhead or data errors). **Aggregate** merges the row with all other Aggregate rows into a single "Other Projects" line, which is useful for grouping small-contribution projects into one summary entry. The default is Aggregate for projects under 2 % of total fees, and Include for the rest. Decisions are saved and reload on future visits.

**How is the Bonus Amount calculated?**
Bonus Amount = **Starting Salary × Total Bonus %**, where Total Bonus % = Productivity Bonus % + Objective Bonus %. The bonus is applied to the consultant's salary *before* the year's raise, not to the post-raise updated salary.

**The performance score scale changed — what happened to existing scores above 4.0?**
Section 2 inputs are now capped at 4.0 (matching the 1–4 scale on the Feedback Form template). Any previously saved scores above 4.0 will display at 4.0 in the input field. If you have historical scores entered on the old 1–5 scale, review and re-enter them on the 1–4 scale for consistency.
