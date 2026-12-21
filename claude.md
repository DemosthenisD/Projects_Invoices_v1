# CLAUDE.md — InvoiceApp

Guidance for Claude Code when working in this repo. Rewritten 2026-12-21 for v1.7 (the previous file described an unrelated IFRS17 unit-test repo).

The workspace behavioural guidelines (Think Before Coding, Simplicity First, Surgical Changes, Goal-Driven Execution) come from `GitProject/CLAUDE.md`, which Claude Code loads automatically for this folder. They are not repeated here.

## What this is

DD's personal invoicing and project-billing tool: **Streamlit + SQLite**, single user, runs locally. It issues invoices (DOCX/PDF), logs them, tracks payments, links invoices to project codes, manages recurring fees, imports time charges, records write-offs, and holds the pipeline/CRM and annual-review modules.

- **Current version: v1.7** (tag `v1.7`, 2026-12-02), branch **`main`** (the former `ux/improvements` branch was merged into `main` on 2026-12-21; work on short branches off `main` from now on). Earlier tags: `v1.2-pre-refactor`, `v1.3`, `v1.6`.
- **Live database:** `data/invoiceapp.db` (git-ignored, contains sensitive data). `data/invoices.db` is an empty placeholder: ignore it.
- **Project record:** `../PROJECTS/InvoiceApp/` (`PROJECT.md` history, `CONTROL.md` owners and order of work). Read `CONTROL.md` before any work.

## Run, test, back up

```bash
streamlit run frontend/App.py            # always from the repo root, never from frontend/
python -m pytest tests/ -v               # 50 tests, pass as of 2026-12-21; use temp databases
```

- **Use Python 3.12** (`C:\Users\d.demosthenous\AppData\Local\Programs\Python\Python312\python.exe`, where streamlit, pandas and pytest are installed). The default `python` on this PC is 3.14 and lacks them.

- Launcher for v1.7: `launch_app_v1.7.bat` (port 8504, expects branch `main`). Other launchers (`launch_app.bat`, `_dev`, `_ux`, `_v1.3`, `_v1.4`, `_v1.6`) are older or branch-specific.
- Secrets in `.streamlit/secrets.toml` (login, ConvertAPI key for PDF, optional `backup_dir`). Never read, print or commit them.
- **Before any script that writes to the database:** use *Data Tables → Backup now* in the app, or copy `data/invoiceapp.db` first.

## Layout

```
frontend/App.py, frontend/pages/   Streamlit pages 0-19 (0 Generate Invoice ... 19 Action Centre)
backend/db.py                      ALL database access (connection, schema/migrations, CRUD)
backend/invoice_gen.py             DOCX placeholder fill + PDF conversion
backend/excel_io.py                Excel import/export
shared/                            config, models (dataclasses), ui helpers
templates/                         .docx invoice templates
exports/                           generated invoices (git-ignored)
docs/                              USER_MANUAL.md, TECHNICAL.md, RELEASE_NOTES.md
scripts/                           one-off utilities and reconciliation tools
tests/                             pytest
Updated_Invoice_v2/                legacy Excel-based version (history only)
```

Schema reference: the `invoices-app` skill (`.claude/skills/invoices-app/SKILL.md`). Dev agent: `.claude/agents/invoice-devcopilot.md`. Read-only data questions: `.claude/agents/reporting-analyst.md`.

## Rules specific to this repo

1. **Invoice data is changed through `backend/db.py` functions, not raw SQL.** Invoice corrections go through `update_invoice` (audited into `invoice_audit`, with a reason), voids through `cancel_invoice`, payments through `add_payment` / `delete_payments`, project-code links through `upsert_invoice_allocations`, recurring links through `invoice_occurrence`. Do not UPDATE the `invoices` table directly.
2. **Invoice numbers are text and are issued by the admin register, which is authoritative** for number, amount, date and paid status (DD, 2026-12-21). `03`, `3` and `003` are the same number; only presentation differs. Duplicate checks ignore leading zeros (`db.normalise_invoice_number`, used by `invoice_number_exists`, `update_invoice` and bulk import; fixed 2026-12-21). IDs are stored exactly as entered. `get_invoice_by_number` (credit-note lookup) still matches the exact string.
3. **Everything else links by internal `id`** (payments, allocations, recurring occurrences, audit). Only credit notes store a number as text (`related_invoice_number`); `update_invoice` rewrites it on renumbering. Number uniqueness is per `(year, invoice_number)`, so swapping two numbers needs a temporary value.
4. **Schema changes** are additive migrations in `db.init_db()`; they run at start-up. Add a test and a note in `docs/TECHNICAL.md`.
5. **Releases:** update `docs/RELEASE_NOTES.md`, `README.md`, `docs/USER_MANUAL.md` and the in-app How to Use page together, then tag. Known gap: README (says V1.3), ARCHITECTURE (pages 0-11 only) and the manual / How to Use page are not yet confirmed as v1.7.
6. Run the tests before saying a task is done. **Always ask before `git push`.**
7. Treat `Review/`, `exports/`, `data/` and `_timecharges/` as sensitive (HR and client data): never commit, never paste contents into external services. See `SENSITIVE_FILES.md`.
8. Leave the unrelated untracked files alone unless asked (`SETUP.md`, `project_status_review*.md`, `reporting-analyst.md`, `report-registry.md`, `template_other/`).
