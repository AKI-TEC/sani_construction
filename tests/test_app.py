from datetime import date
from app import create_app
from app.extensions import db
from app.models import Attendance, Company, CompanyAddress, CompanyDocumentSettings, CompanyFinancialSettings, CompanyTaxSettings, Customer, Expense, ExpenseCategory, ItemCatalog, Labour, LabourPayment, Project, Purchase, Quotation, SalesOrder, Invoice, User


class TestConfig:
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SECRET_KEY = "test"


def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        from app.expenses.services import CATEGORY_DEFINITIONS
        for item in CATEGORY_DEFINITIONS:
            db.session.add(ExpenseCategory(name=item['name'], code=item['code'], display_order=item['order']))
        user = User(username="admin", email="admin@example.test"); user.set_password("password123")
        db.session.add(user); db.session.commit()
    return application


def test_login_and_protected_route():
    client = app().test_client()
    assert client.get("/").status_code == 302
    response = client.post("/auth/login", data={"identity":"admin", "password":"password123"}, follow_redirects=True)
    assert b"Your workspace" in response.data


def test_settings_need_admin_password_before_editing_and_save_bank_details():
    application = app()
    with application.app_context():
        company = Company(name="JS Enterprise")
        company.address = CompanyAddress(country_code="IN")
        company.financial = CompanyFinancialSettings()
        company.tax = CompanyTaxSettings(country_code="IN")
        company.documents = CompanyDocumentSettings()
        db.session.add(company)
        db.session.commit()
    client = application.test_client()
    client.post("/auth/login", data={"identity": "admin", "password": "password123"})

    assert client.get("/settings/edit").location.endswith("/settings/unlock")
    assert b"Incorrect admin password" in client.post("/settings/unlock", data={"password": "wrong"}, follow_redirects=True).data
    unlocked = client.post("/settings/unlock", data={"password": "password123"}, follow_redirects=True)
    assert b"Edit company settings" in unlocked.data

    response = client.post("/settings/edit", data={
        "name": "JS Enterprise", "country_code": "IN", "invoice_due_days": "15",
        "bank_name": "Union Bank", "account_number": "123456", "branch_name": "Manicktalla", "ifsc_code": "UBIN0000001",
    }, follow_redirects=True)
    assert b"Company settings saved successfully" in response.data
    with application.app_context():
        bank = Company.query.one().bank_accounts[0]
        assert (bank.bank_name, bank.account_number, bank.branch_name, bank.ifsc_code) == ("Union Bank", "123456", "Manicktalla", "UBIN0000001")


def test_user_profile_is_password_gated_and_can_change_password():
    application = app()
    client = application.test_client()
    client.post("/auth/login", data={"identity": "admin", "password": "password123"})
    assert client.get("/settings/profile").location.endswith("/settings/unlock?next=profile")
    unlocked = client.post("/settings/unlock", data={"next": "profile", "password": "password123"}, follow_redirects=True)
    assert b"User profile" in unlocked.data
    saved = client.post("/settings/profile", data={
        "username": "admin", "email": "admin@example.test", "new_password": "changed-password", "confirm_password": "changed-password",
    }, follow_redirects=True)
    assert b"User profile updated" in saved.data
    with application.app_context():
        assert User.query.one().check_password("changed-password")


def test_gst_purchase_feeds_input_tax_and_exports():
    application = app()
    client = application.test_client()
    client.post("/auth/login", data={"identity": "admin", "password": "password123"})
    response = client.post("/purchases/new", data={
        "supplier_name": "Steel Supplier", "purchase_date": "2026-11-07", "supplier_invoice_number": "SUP-01",
        "tax_mode": "gst", "taxable_amount": "1000", "tax_rate": "18",
    })
    assert response.status_code == 302
    with application.app_context():
        purchase = Purchase.query.one()
        assert str(purchase.tax_amount) == "180.00"
    report = client.get("/gst/gstr-3b.json?month=2026-11")
    assert report.json["eligible_itc"]["input_tax_credit"] == "180.00"
    assert client.get("/gst/gstr-1.csv?month=2026-11").status_code == 200
    assert client.get("/gst/gstr-3b.csv?month=2026-11").status_code == 200


def test_office_tiffin_saves_expense():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/expenses/new", data={"category":"office_tiffin", "subcategory":"Tea", "amount":"45.50", "transaction_date":"2026-10-26"})
    assert b"Expense saved successfully" in response.data
    with application.app_context():
        assert Expense.query.count() == 1


def test_negative_amount_rejected():
    client = app().test_client(); client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/expenses/new", data={"category":"office_tiffin", "subcategory":"Tea", "amount":"-45", "transaction_date":"2026-10-26"})
    assert b"amount greater than zero" in response.data


def test_labour_registration_and_editing():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/labour/new", data={"name":"  Sofiullah  ", "wages_type":"Monthly", "wages":"25000.00"}, follow_redirects=True)
    assert b"JS00001" in response.data
    with application.app_context():
        labour = Labour.query.one()
        assert labour.name == "Sofiullah"
        assert str(labour.wages) == "25000.00"
    response = client.post("/labour/JS00001/edit", data={"name":"Sofiullah Khan", "wages_type":"Daily", "wages":"450"}, follow_redirects=True)
    assert b"Labour details updated" in response.data
    with application.app_context():
        assert Labour.query.one().employee_id == "JS00001"


def test_attendance_saves_and_updates_by_labour_project_date():
    application = app()
    with application.app_context():
        labour = Labour(employee_id="JS00001", name="Imran", wages_type="Daily", wages="450")
        project = Project(name="Project Alpha")
        db.session.add_all([labour, project]); db.session.commit()
        labour_id, project_id = labour.id, project.id
    client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    assert client.get("/attendance").status_code == 200
    assert client.get(f"/attendance/entry?project_id={project_id}&date=2026-10-26").status_code == 200
    import json
    data = {"2026-10-26": {str(labour_id): "Full Day"}}
    client.post("/attendance/save", data={"project_id": project_id, "records": json.dumps(data)})
    data["2026-10-26"][str(labour_id)] = "Half Day"
    client.post("/attendance/save", data={"project_id": project_id, "records": json.dumps(data)})
    with application.app_context():
        item = Attendance.query.one()
        assert item.work_time == "Half Day"
        assert str(item.calculated_rate) == "225.00"


def test_labour_accounts_calculates_attendance_and_money_taken():
    application = app()
    with application.app_context():
        labour = Labour(employee_id="JS00001", name="Imran", wages_type="Daily", wages="450")
        project = Project(name="Project Alpha")
        db.session.add_all([labour, project]); db.session.commit()
        attendance = Attendance(labour_id=labour.id, project_id=project.id, attendance_date=date(2026, 10, 26), work_time="Full Day", work_multiplier="1", wage_type_snapshot="Daily", wage_amount_snapshot="450", calculated_rate="450", created_by=1)
        db.session.add(attendance); db.session.commit()
    client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.get("/labour/JS00001/accounts?month=2026-10")
    assert b"450.00" in response.data
    response = client.post("/labour/JS00001/accounts", data={"month":"2026-10", "payment_type":"Advance", "amount":"100", "payment_date":"2026-10-27", "note":"Travel advance"}, follow_redirects=True)
    assert b"Money record added" in response.data
    assert b"350.00" in response.data
    response = client.get("/labour/JS00001/accounts/history")
    assert b"27 Oct 2026" in response.data
    assert b"Advance" in response.data
    assert b"Recorded in employee account" in response.data
    with application.app_context():
        assert LabourPayment.query.one().amount == 100


def test_labour_payment_expense_syncs_to_labour_and_accounting():
    application = app()
    with application.app_context():
        labour = Labour(employee_id="JS00001", name="Imran", wages_type="Daily", wages="450")
        db.session.add(labour); db.session.commit()
        labour_id = labour.id
    client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/expenses/new", data={
        "category": "labour_payment",
        "labour_id": labour_id,
        "payment_type": "Advance",
        "note": "Travel advance",
        "amount": "100",
        "transaction_date": "2026-11-04",
    })
    assert b"Expense saved successfully" in response.data
    with application.app_context():
        assert Expense.query.filter_by(amount=100).count() == 1
        payment = LabourPayment.query.one()
        assert payment.expense_id == Expense.query.one().id
    assert b"Labour Payment" in client.get("/accounting?from=2026-11-01&to=2026-11-30").data
    assert b"100.00" in client.get("/labour/JS00001/accounts?month=2026-11").data


def test_quotation_confirmation_creates_invoice_only():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/sales/quotations/new", data={
        "customer_name": "Acme Works",
        "customer_gstin": "19ABCDE1234F1Z5",
        "quotation_date": "2026-10-26",
        "valid_until": "2026-11-10",
        "tax_rate": "18",
        "description[]": ["Site materials", "Installation"],
        "quantity[]": ["2", "1"],
        "unit_price[]": ["1000", "500"],
    })
    assert response.status_code == 302
    with application.app_context():
        quotation = Quotation.query.one()
        assert quotation.quotation_number.startswith("QT-")
        assert str(quotation.total) == "2950.00"
        quotation_id = quotation.id
    draft_detail = client.get(f"/sales/quotations/{quotation_id}")
    assert b"Quotation created" in draft_detail.data
    assert b"data-lucide=\"x-circle\"" in draft_detail.data
    assert client.get(f"/sales/quotations/{quotation_id}/print").status_code == 200
    quotation_pdf = client.get(f"/sales/quotations/{quotation_id}/pdf")
    assert quotation_pdf.status_code == 200
    assert quotation_pdf.mimetype == "application/pdf"
    assert quotation_pdf.data.startswith(b"%PDF-")
    response = client.post(f"/sales/quotations/{quotation_id}/create-invoice", follow_redirects=True)
    assert b"Quotation converted to invoice" in response.data
    assert b"Print invoice" in response.data
    assert b"Print quotation" not in response.data
    assert b"Invoice issued" in response.data
    assert b"Paid" in response.data
    with application.app_context():
        assert SalesOrder.query.count() == 0
        invoice = Invoice.query.one()
        assert invoice.invoice_number.startswith("INV-")
        invoice_id = invoice.id
    assert client.get(f"/sales/invoices/{invoice_id}").status_code == 200
    invoice_pdf = client.get(f"/sales/invoices/{invoice_id}/pdf")
    assert invoice_pdf.status_code == 200
    assert invoice_pdf.mimetype == "application/pdf"
    assert invoice_pdf.data.startswith(b"%PDF-")
    assert "INV-" in invoice_pdf.headers["Content-Disposition"]
    payment = client.post(f"/accounting/invoices/{invoice_id}/receive-payment", follow_redirects=True)
    assert payment.status_code == 200
    assert b"Payment received" in payment.data
    with application.app_context():
        assert Invoice.query.get(invoice_id).status == "paid"
    assert b"Paid" in client.get(f"/sales/quotations/{quotation_id}").data


def test_quotation_uses_single_gst_rate():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/sales/quotations/new", data={
        "customer_name": "Separate Tax Customer",
        "customer_gstin": "19ABCDE1234F1Z5",
        "quotation_date": "2026-10-26",
        "tax_rate": "18",
        "description[]": ["Materials"],
        "quantity[]": ["1"],
        "unit_price[]": ["1000"],
    })
    assert response.status_code == 302
    with application.app_context():
        quotation = Quotation.query.one()
        assert quotation.tax_mode == "gst"
        assert str(quotation.tax_rate) == "18.00"
        assert str(quotation.cgst_rate) == "0.00"
        assert str(quotation.sgst_rate) == "0.00"
        assert str(quotation.tax_amount) == "180.00"
        assert str(quotation.total) == "1180.00"
        quotation_id = quotation.id
    document = client.get(f"/sales/quotations/{quotation_id}/print")
    assert b"CGST" in document.data
    assert b"SGST/UTGST" in document.data
    assert b"9.00%" in document.data


def test_quotation_amount_flow_rounds_each_stage_consistently():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/sales/quotations/new", data={
        "customer_name": "Rounding Customer",
        "customer_gstin": "19ABCDE1234F1Z5",
        "quotation_date": "2026-10-26",
        "tax_rate": "18",
        "discount_mode": "percentage",
        "discount_value": "12.5",
        "description[]": ["First", "Second"],
        "quantity[]": ["3", "2"],
        "unit_price[]": ["10.005", "20.005"],
    })
    assert response.status_code == 302
    with application.app_context():
        quotation = Quotation.query.one()
        # Unit prices round first: 30.03 + 40.02 = 70.05.
        assert str(quotation.subtotal) == "70.05"
        assert str(quotation.discount_amount) == "8.76"
        assert str(quotation.net_amount) == "61.29"
        assert str(quotation.tax_amount) == "11.03"
        assert str(quotation.total) == "72.32"


def test_new_quotation_page_renders_after_login():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.get("/sales/quotations/new")
    assert response.status_code == 200
    assert b"Create quotation" in response.data
    assert b"GST" in response.data
    assert b"CGST / SGST" not in response.data


def test_customer_details_are_saved_and_suggested_for_quotations():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/sales/quotations/new", data={
        "customer_name": "Acme Interiors", "customer_email": "accounts@acme.test", "customer_phone": "9000000000",
        "customer_address": "12 Market Road, Kolkata", "customer_gstin": "19ABCDE1234F1Z5", "customer_state": "West Bengal", "customer_state_code": "19",
        "shipping_name": "Acme Site", "shipping_address": "Tower 3, Rajarhat", "destination": "Rajarhat site",
        "quotation_date": "2026-10-26", "tax_rate": "18", "description[]": ["Installation"], "quantity[]": ["1"], "unit_price[]": ["1000"],
    })
    assert response.status_code == 302
    with application.app_context():
        customer = Customer.query.one()
        item = ItemCatalog.query.one()
        assert customer.billing_address == "12 Market Road, Kolkata"
        assert item.description == "Installation"
        assert str(item.unit_price) == "1000.00"
        quotation = Quotation.query.one()
        assert quotation.destination == "Rajarhat site"
        quotation_id = quotation.id
    suggestions = client.get("/sales/customers/suggestions?q=Acme")
    assert suggestions.status_code == 200
    assert suggestions.json[0]["customer_gstin"] == "19ABCDE1234F1Z5"
    item_suggestions = client.get("/sales/items/suggestions?q=Install")
    assert item_suggestions.json[0]["description"] == "Installation"
    document = client.get(f"/sales/quotations/{quotation_id}/print")
    assert b"Acme Site" in document.data
    assert b"js-enterprise-logo.png" in document.data


def test_sales_dashboard_renders_after_login():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.get("/sales")
    assert response.status_code == 200
    assert b"Turn opportunities into revenue" in response.data
    assert b"Total quotations" in response.data
    assert response.data.count(b'href="/sales/quotations/new"') == 1


def test_accounting_dashboard_renders_with_period_filter():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.get("/accounting?from=2026-10-01&to=2026-10-31")
    assert response.status_code == 200
    assert b"FINANCE CONTROL CENTRE" in response.data
    assert b"Expenses by category" in response.data
    assert b"Recent ledger activity" in response.data


def test_rejected_quotation_marks_next_stage_with_cross_icon():
    application = app(); client = application.test_client()
    client.post("/auth/login", data={"identity":"admin", "password":"password123"})
    response = client.post("/sales/quotations/new", data={
        "customer_name": "Rejected Customer",
        "quotation_date": "2026-10-26",
        "description[]": ["Service"],
        "quantity[]": ["1"],
        "unit_price[]": ["100"],
    })
    quotation_id = int(response.headers["Location"].rsplit("/", 1)[-1])
    response = client.post(f"/sales/quotations/{quotation_id}/reject", follow_redirects=True)
    assert response.status_code == 200
    assert b"Quotation rejected" in response.data
    assert b"data-lucide=\"x-circle\"" in response.data
