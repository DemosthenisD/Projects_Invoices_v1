"""Align the app's invoice records with the admin register. DRY-RUN unless --apply is given.

Usage (Python 3.12, from the repo root):
    python scripts/apply_admin_register_alignment.py REGISTER.csv            # show the plan only
    python scripts/apply_admin_register_alignment.py REGISTER.csv --apply    # backup, then write

Rules (DD, 2026-12-21; the admin register is authoritative):
  * Number: an app invoice that matches an admin row on client + net amount takes the admin number.
    App invoices not in the register are voided and parked under 'TBC-<client>' so their number is free
    (restore and re-number them when the admin issues them).
  * Date: keep the app date when its year+month equal the admin Bill Period; otherwise use the admin
    month/year with sequenced days (1, 2, 3 ... by invoice number) so dates follow the numbering.
  * Paid: keep the app's payment date if it is after the issue date, otherwise issue date + 1 month.
    A paid admin invoice with no payment record in the app gets one (amount = admin Paid).
  * Project code: if an invoice has no code link and its project has exactly one code, link it (full net).
Every change goes through backend/db.py functions (audited, reason recorded). Nothing else is touched.
"""
import argparse
import calendar
import importlib.util
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import backend.db as db                       # noqa: E402
from backend import backup                    # noqa: E402

spec = importlib.util.spec_from_file_location("reconcile", ROOT / "scripts" / "reconcile_admin_register.py")
rec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rec)

REASON = "Aligned to admin register (2026-12-21)"


def add_month(d: str) -> str:
    y, m, day = map(int, d.split("-"))
    m += 1
    if m > 12:
        y, m = y + 1, 1
    return f"{y}-{m:02d}-{min(day, calendar.monthrange(y, m)[1]):02d}"


def build_plan(reg, app):
    res = rec.reconcile(reg, app)
    by_id = app.set_index("id")
    paired = res[res["app_id"].notna() & res["admin_no"].notna()].copy()
    paired["app_id"] = paired["app_id"].astype(int)
    steps = []                                                    # (order, app_id, kind, args, text)

    for _, r in res[res["status"] == "NOT_IN_REGISTER"].iterrows():   # 1. free numbers first
        a = by_id.loc[int(r["app_id"])]
        steps.append((1, int(r["app_id"]), "park", {"number": f"TBC-{a['client'].split()[0].upper()}"},
                      f"VOID invoice id {int(r['app_id'])} (no. {a['invoice_number']}, {a['client']}, {a['net']:,.2f}): "
                      f"not in admin register; number {a['invoice_number']} freed, parked as TBC-{a['client'].split()[0].upper()}"))
    for _, r in paired[paired["status"] == "RENUMBER"].iterrows():    # 2. renumber
        no = rec.norm_no(r["admin_no"])
        steps.append((2, r["app_id"], "number", {"number": no},
                      f"RENUMBER id {r['app_id']} ({r['client_code']}, {r['app_net']:,.2f}): {r['app_no']} -> {no}"))

    # 3. dates: keep when year+month agree, else admin month with sequenced days
    new_date = {}
    changing = {}
    for _, r in paired.iterrows():
        a = by_id.loc[r["app_id"]]
        m, y = (r["admin_period"].split("/") + ["", ""])[:2]
        if not (m.isdigit() and y.isdigit()):
            new_date[r["app_id"]] = a["date"]; continue
        if str(a["date"])[:7] == f"{y}-{int(m):02d}":
            new_date[r["app_id"]] = a["date"]
        else:
            changing.setdefault((int(y), int(m)), []).append(r)
    for (y, m), rows in changing.items():
        for day, r in enumerate(sorted(rows, key=lambda x: int(rec.norm_no(x["admin_no"]))), start=1):
            new_date[r["app_id"]] = f"{y}-{m:02d}-{day:02d}"
            a = by_id.loc[r["app_id"]]
            steps.append((3, r["app_id"], "date", {"date": new_date[r["app_id"]]},
                          f"DATE id {r['app_id']} (admin no. {r['admin_no']}): {a['date']} -> {new_date[r['app_id']]}"))
    seq = sorted(paired.itertuples(), key=lambda x: int(rec.norm_no(x.admin_no)))
    for prev, cur in zip(seq, seq[1:]):
        if new_date[cur.app_id] < new_date[prev.app_id]:
            steps.append((9, cur.app_id, "warn", {}, f"WARNING dates not in numbering order: admin {prev.admin_no} "
                          f"({new_date[prev.app_id]}) is after admin {cur.admin_no} ({new_date[cur.app_id]})"))

    # 4. payments
    with db.get_connection() as conn:
        pay = {int(r["invoice_id"]): [dict(x) for x in conn.execute(
            "SELECT amount, date FROM payments WHERE invoice_id=? ORDER BY date, id", (int(r["invoice_id"]),))]
               for r in conn.execute("SELECT DISTINCT invoice_id FROM payments")}
    for _, r in paired.iterrows():
        aid, a = r["app_id"], by_id.loc[r["app_id"]]
        issue = new_date[aid]
        ps = pay.get(aid, [])
        if ps and any(p["date"] <= issue for p in ps):
            fixed = [{"amount": p["amount"], "date": p["date"] if p["date"] > issue else add_month(issue)} for p in ps]
            steps.append((4, aid, "repay", {"payments": fixed},
                          f"PAYMENT dates id {aid}: moved to issue date + 1 month ({add_month(issue)})"))
        elif not ps and r["admin_paid"] > rec.TOL:
            when = a["paid_date"] if a["paid_date"] and a["paid_date"] > issue else add_month(issue)
            steps.append((4, aid, "pay", {"amount": float(r["admin_paid"]), "date": when},
                          f"PAYMENT id {aid}: add {r['admin_paid']:,.2f} dated {when} (admin shows paid; app had no payment record)"))

    # 5. project-code link
    with db.get_connection() as conn:
        for _, r in paired[paired["app_codes"] == ""].iterrows():
            a = by_id.loc[r["app_id"]]
            pid = conn.execute("SELECT project_id FROM invoices WHERE id=?", (r["app_id"],)).fetchone()["project_id"]
            codes = conn.execute("SELECT id, client_code, client_suffix FROM project_codes WHERE project_id=?", (pid,)).fetchall() if pid else []
            if len(codes) == 1:
                steps.append((5, r["app_id"], "alloc", {"project_code_id": codes[0]["id"], "amount": float(a["net"])},
                              f"CODE LINK id {r['app_id']}: -> {codes[0]['client_code']}-{codes[0]['client_suffix']} ({a['net']:,.2f})"))
            else:
                steps.append((9, r["app_id"], "warn", {}, f"NO AUTO LINK id {r['app_id']}: project has {len(codes)} codes, link by hand"))
    for _, r in res[res["status"] == "MISSING_IN_APP"].iterrows():
        steps.append((9, 0, "warn", {}, f"NOT IN APP: admin {r['admin_no']} {r['client_code']} {r['admin_net']:,.2f} "
                      f"(to be issued in the app by DD)"))
    return sorted(steps, key=lambda s: s[0])


def execute(steps):
    for _, aid, kind, a, text in steps:
        if kind == "park":
            db.update_invoice(aid, {"invoice_number": a["number"]}, REASON + ": not in register, parked")
            db.cancel_invoice(aid, REASON + ": not yet issued by admin; restore and re-number when issued")
        elif kind == "number":
            db.update_invoice(aid, {"invoice_number": a["number"]}, REASON)
        elif kind == "date":
            db.update_invoice(aid, {"date": a["date"]}, REASON)
        elif kind == "repay":
            db.delete_payments(aid)
            for p in a["payments"]:
                db.add_payment(aid, p["amount"], p["date"], "date aligned to admin register")
        elif kind == "pay":
            db.add_payment(aid, a["amount"], a["date"], "recorded to match admin register")
        elif kind == "alloc":
            db.upsert_invoice_allocations(aid, [{"project_code_id": a["project_code_id"], "amount": a["amount"]}])
            with db.get_connection() as conn:
                db._audit(conn, aid, "edit", "allocations", "", "1 code(s)", REASON)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("register")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    reg, app = rec.load_register(Path(args.register)), rec.load_app(Path(db.DB_PATH))
    steps = build_plan(reg, app)
    print(f"Database: {db.DB_PATH}\n")
    for s in steps:
        print(" -", s[4])
    if not args.apply:
        print("\nDRY-RUN: nothing written. Add --apply to backup and write.")
        return
    if any(s[2] == "warn" and s[4].startswith("WARNING") for s in steps):
        sys.exit("Aborting: fix the warnings above first.")
    b = backup.create_backup(include_exports=False)
    print(f"\nBackup: {b['path']} (integrity: {b['integrity']})")
    execute(steps)
    print("Applied. Re-checking against the register:\n")
    after = rec.reconcile(reg, rec.load_app(Path(db.DB_PATH)))
    print(after["status"].value_counts().to_string())
    print(after[after["issues"].fillna("") != ""][["status", "admin_no", "app_no", "issues"]].to_string(index=False))


if __name__ == "__main__":
    main()
