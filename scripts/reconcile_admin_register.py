"""Compare the admin invoice register with the invoices in the app. READ-ONLY.

Usage (Python 3.12):
    python scripts/reconcile_admin_register.py REGISTER.xlsx|csv [--db data/invoiceapp.db] [--out reconciliation/report.xlsx]

The admin register is authoritative for number, amount, date and paid status.
This script never writes to the database: it opens it read-only and writes an Excel report.

Register columns (names are matched case-insensitively; extra columns are ignored):
    Client Code, Name, Bill ID, Bill Period (MM/YYYY), Invoice (gross), Invoice w/o tax (net),
    Unpaid (+tax), Paid (+tax), Write Off (+tax), Final
    optional: Invoice Date, Paid Date
"""
import argparse
import re
import sqlite3
import sys
from datetime import date
from pathlib import Path

import pandas as pd

TOL = 0.01
ALIASES = {
    "client_code": ["client code", "client_code"],
    "name": ["name", "client", "client name"],
    "bill_id": ["bill id", "bill_id", "invoice no", "invoice number", "number"],
    "period": ["bill period", "period"],
    "gross": ["invoice", "invoice (gross)", "gross"],
    "net": ["invoice w/o tax", "invoice w/o vat", "net", "net amount"],
    "unpaid": ["unpaid (+tax)", "unpaid"],
    "paid": ["paid (+tax)", "paid"],
    "writeoff": ["write off (+tax)", "write-off (+tax)", "written off (+tax)", "write off"],
    "final": ["final"],
    "date": ["invoice date", "date", "issue date"],
}


def norm_no(value) -> str:
    """'03', '3', '003', 3.0 -> '3'. Non-numeric ids are kept (upper-cased, trimmed)."""
    s = str(value).strip()
    if re.fullmatch(r"\d+(\.0+)?", s):
        return str(int(float(s)))
    return s.upper()


def to_num(v) -> float:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return 0.0
    s = str(v).replace(",", "").replace("\u00a0", "").strip()
    return float(s) if s not in ("", "-") else 0.0


def truthy(v) -> bool:
    return str(v).strip().lower() in {"y", "yes", "true", "1", "x", "\u2713", "\u2714", "final"}


def load_register(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(path, dtype=str, encoding="utf-8-sig") if path.suffix.lower() == ".csv" else pd.read_excel(path, dtype=str)
    lower = {c.strip().lower(): c for c in raw.columns}
    cols = {}
    for key, names in ALIASES.items():
        for n in names:
            if n in lower:
                cols[key] = lower[n]
                break
    for need in ("client_code", "bill_id", "net"):
        if need not in cols:
            sys.exit(f"Register is missing a column for '{need}'. Found: {list(raw.columns)}")
    out = pd.DataFrame()
    for key, col in cols.items():
        out[key] = raw[col]
    out = out[out["bill_id"].notna() & (out["bill_id"].astype(str).str.strip() != "")].copy()
    for k in ("gross", "net", "unpaid", "paid", "writeoff"):
        out[k] = out[k].map(to_num) if k in out else 0.0
    out["final"] = out["final"].map(truthy) if "final" in out else False
    out["bill_id_raw"] = out["bill_id"].astype(str).str.strip()
    out["no"] = out["bill_id"].map(norm_no)
    out["client_code"] = out["client_code"].astype(str).str.strip().str.upper()
    period = out["period"] if "period" in out else pd.Series([""] * len(out), index=out.index)
    out["period"] = period.fillna("").astype(str).str.strip()
    out["year"] = out["period"].str.extract(r"(\d{4})")[0].astype(float)
    if "date" in out:
        out["year"] = out["year"].fillna(pd.to_datetime(out["date"], errors="coerce", dayfirst=True).dt.year)
    out["year"] = out["year"].fillna(date.today().year).astype(int)
    return out.reset_index(drop=True)


def load_app(db_path: Path) -> pd.DataFrame:
    con = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    q = """
    SELECT i.id, i.invoice_number, i.year, i.date, i.type, i.status, i.paid_date,
           i.amount, i.vat_amount, i.expenses_net, i.expenses_vat,
           cl.name AS client, cl.client_code, p.name AS project, i.project_name,
           (SELECT group_concat(DISTINCT pc.client_code || '-' || pc.client_suffix)
              FROM invoice_allocations a JOIN project_codes pc ON pc.id = a.project_code_id
             WHERE a.invoice_id = i.id) AS codes,
           (SELECT COALESCE(SUM(a.amount), 0) FROM invoice_allocations a WHERE a.invoice_id = i.id) AS alloc_sum,
           (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE invoice_id = i.id) AS paid,
           (SELECT COUNT(*) FROM recurring_fee_occurrences o WHERE o.invoice_id = i.id) AS rec_links,
           (SELECT COUNT(*) FROM invoice_allocations a
              JOIN recurring_fees f ON f.project_code_id = a.project_code_id AND f.status = 'Active'
             WHERE a.invoice_id = i.id) AS rec_fees_on_codes
      FROM invoices i
      LEFT JOIN clients cl ON cl.id = i.client_id
      LEFT JOIN projects p ON p.id = i.project_id
     WHERE COALESCE(i.status, '') != 'cancelled'
    """
    df = pd.read_sql_query(q, con)
    con.close()
    df["no"] = df["invoice_number"].map(norm_no)
    df["net"] = df["amount"] + df["expenses_net"]
    df["gross"] = df["net"] + df["vat_amount"] + df["expenses_vat"]
    df["client_code"] = df["client_code"].fillna("").str.upper()
    return df


def reconcile(reg: pd.DataFrame, app: pd.DataFrame) -> pd.DataFrame:
    rows, used = [], set()

    def find(r, same_no, same_net):
        c = app[(~app["id"].isin(used)) & (app["year"] == r["year"]) & (app["client_code"] == r["client_code"])]
        if same_no:
            c = c[c["no"] == r["no"]]
        if same_net:
            c = c[(c["net"] - r["net"]).abs() <= TOL]
        return c

    pairs = {}  # reg index -> (app id, category)
    for i, r in reg.iterrows():                                   # A: same number, client, net
        c = find(r, True, True)
        if len(c):
            pairs[i] = (c.iloc[0]["id"], "ALIGNED"); used.add(c.iloc[0]["id"])
    for i, r in reg.iterrows():                                   # B: same client + net, other number
        if i in pairs:
            continue
        c = find(r, False, True)
        if len(c):
            c = c.assign(d=c["no"].map(lambda n: abs(int(n) - int(r["no"])) if n.isdigit() and r["no"].isdigit() else 10**6))
            best = c.sort_values(["d", "id"]).iloc[0]
            pairs[i] = (best["id"], "RENUMBER"); used.add(best["id"])
    for i, r in reg.iterrows():                                   # C: same number + client, other amount
        if i in pairs:
            continue
        c = find(r, True, False)
        if len(c):
            pairs[i] = (c.iloc[0]["id"], "AMOUNT_DIFFERS"); used.add(c.iloc[0]["id"])

    by_id = app.set_index("id")
    for i, r in reg.iterrows():
        issues = []
        if i in pairs:
            aid, cat = pairs[i]
            a = by_id.loc[aid]
            if cat == "RENUMBER":
                issues.append(f"app number {a['invoice_number']} -> admin {r['bill_id_raw']}")
            if abs(a["net"] - r["net"]) > TOL:
                issues.append(f"net: app {a['net']:,.2f} vs admin {r['net']:,.2f}")
            if r["gross"] and abs(a["gross"] - r["gross"]) > TOL:
                issues.append(f"gross: app {a['gross']:,.2f} vs admin {r['gross']:,.2f}")
            if abs(a["paid"] - r["paid"]) > TOL:
                issues.append(f"payments: app {a['paid']:,.2f} vs admin paid {r['paid']:,.2f}")
            if r["final"] and a["status"] != "paid":
                issues.append(f"admin final but app status '{a['status']}'")
            if not r["final"] and a["status"] == "paid":
                issues.append("app paid but admin not final")
            m = re.match(r"(\d{1,2})/(\d{4})", r["period"])
            if m and str(a["date"])[:4].isdigit() and int(str(a["date"])[5:7]) != int(m.group(1)):
                issues.append(f"check date: admin period {r['period']} vs app date {a['date']}")
            if not a["codes"]:
                issues.append("no project-code link")
            elif abs(a["alloc_sum"] - a["net"]) > TOL:
                issues.append(f"allocations {a['alloc_sum']:,.2f} != net {a['net']:,.2f}")
            if a["rec_fees_on_codes"] and not a["rec_links"]:
                issues.append("recurring fee on this code, period not linked")
            if cat == "ALIGNED" and issues:
                cat = "ALIGNED_CHECK_LINKS"
            rows.append(dict(status=cat, admin_no=r["bill_id_raw"], year=r["year"], client_code=r["client_code"],
                             admin_name=r.get("name", ""), admin_period=r["period"], admin_net=r["net"],
                             admin_paid=r["paid"], admin_final="Y" if r["final"] else "",
                             app_id=int(aid), app_no=a["invoice_number"], app_date=a["date"], app_net=a["net"],
                             app_paid=a["paid"], app_status=a["status"], app_project=a["project_name"] or a["project"],
                             app_codes=a["codes"] or "", issues="; ".join(issues)))
        else:
            held = app[(app["year"] == r["year"]) & (app["no"] == r["no"])]
            note = ""
            if len(held):
                h = held.iloc[0]
                note = f"admin number {r['bill_id_raw']} is held in the app by id {h['id']} ({h['client']}, {h['net']:,.2f})"
            rows.append(dict(status="MISSING_IN_APP", admin_no=r["bill_id_raw"], year=r["year"], client_code=r["client_code"],
                             admin_name=r.get("name", ""), admin_period=r["period"], admin_net=r["net"],
                             admin_paid=r["paid"], admin_final="Y" if r["final"] else "", issues=note))
    years = set(reg["year"])
    for _, a in app[(~app["id"].isin(used)) & (app["year"].isin(years))].iterrows():
        rows.append(dict(status="NOT_IN_REGISTER", year=a["year"], client_code=a["client_code"],
                         app_id=int(a["id"]), app_no=a["invoice_number"], app_date=a["date"], app_net=a["net"],
                         app_paid=a["paid"], app_status=a["status"], app_project=a["project_name"] or a["project"],
                         app_codes=a["codes"] or "", issues="in app, not in admin register (confirm with admin)"))
    order = {"MISSING_IN_APP": 0, "NOT_IN_REGISTER": 1, "AMOUNT_DIFFERS": 2, "RENUMBER": 3, "ALIGNED_CHECK_LINKS": 4, "ALIGNED": 5}
    out = pd.DataFrame(rows)
    out["_o"] = out["status"].map(order)
    return out.sort_values(["_o", "year", "admin_no", "app_no"], na_position="last").drop(columns="_o").reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("register")
    ap.add_argument("--db", default="data/invoiceapp.db")
    ap.add_argument("--out")
    args = ap.parse_args()
    reg, app = load_register(Path(args.register)), load_app(Path(args.db))
    res = reconcile(reg, app)
    summary = res["status"].value_counts().rename_axis("status").reset_index(name="rows")
    out = Path(args.out or f"reconciliation/reconciliation_{date.today():%Y%m%d}.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out, engine="openpyxl") as xw:
        summary.to_excel(xw, sheet_name="Summary", index=False)
        res.to_excel(xw, sheet_name="Reconciliation", index=False)
        for ws in xw.book.worksheets:
            ws.freeze_panes = "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in col) + 2))
    print(summary.to_string(index=False))
    print(f"\nRead-only: no database changes made.\nReport: {out}")


if __name__ == "__main__":
    main()
