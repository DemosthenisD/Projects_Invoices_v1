import sys
import types

import docx
import pytest

import backend.db as db
import backend.invoice_gen as invoice_gen
from shared.ui import latest_template


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "t.db"))
    db.init_db()


def test_po_number_stored_on_project_and_invoice():
    client = db.add_client(name="C")
    project = db.add_project(client, "P", po_number=" 4900 ")
    assert db.get_projects(client)[0].po_number == "4900"
    db.update_project(project, "", 0.0, "template2_v5", "Active")
    assert db.get_projects(client)[0].po_number == "4900"  # None keeps it

    inv = db.add_invoice(client, "1", 2026, "2026-01-01", 10.0, 0.0,
                         project_id=project, po_number="77")
    db.update_invoice(inv, {"po_number": "88"}, reason="fix")
    assert db.get_invoices()[0].po_number == "88"
    assert db.get_linked_invoice_ids() == set()

    db.bulk_import_invoices([{"invoice_number": "2", "date": "2026-02-01",
                              "client_id": client, "project_id": project}])
    assert {i.invoice_number: i.po_number for i in db.get_invoices()}["2"] == "4900"


def test_pdf_written_before_word_error_is_kept(tmp_path, monkeypatch):
    def convert(_docx, pdf):
        open(pdf, "w").close()
        raise AttributeError("Open.SaveAs")

    monkeypatch.setitem(sys.modules, "docx2pdf", types.SimpleNamespace(convert=convert))
    path = str(tmp_path / "a.docx")
    assert invoice_gen.convert_to_pdf(path) == str(tmp_path / "a.pdf")


def test_latest_template():
    names = ["template1_v3", "template2_v3", "template2_v5", "template2_v10"]
    assert latest_template("template2_v3", names) == "template2_v10"
    assert latest_template("settlement", names) == "settlement"


@pytest.mark.parametrize("name", ["template1_v5", "template2_v5"])
def test_v5_template_one_paragraph_per_address_line(name, tmp_path, monkeypatch):
    monkeypatch.setattr(invoice_gen, "EXPORTS_DIR", str(tmp_path))
    path = invoice_gen.generate_invoice(
        {"placeholder1": "Client", "placeholder2": "Line 1\nLine 2\n", "placeholder_po": "PO #5"}, name)
    cells = docx.Document(path).tables[0].rows[0].cells
    assert [p.text for p in cells[0].paragraphs][:4] == ["Client", "", "Line 1", "Line 2"]
    assert "PO #5" in [p.text for p in cells[-1].paragraphs]
    assert "{{placeholder2}}" not in "".join(c.text for c in cells)
