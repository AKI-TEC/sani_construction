import csv
import io
from datetime import date
from decimal import Decimal

from flask import Blueprint, Response, jsonify, render_template, request
from flask_login import login_required

from app.models import Invoice, Purchase

bp = Blueprint("gst", __name__, url_prefix="/gst")


def _period():
    today = date.today()
    raw = request.args.get("month", today.strftime("%Y-%m"))
    try:
        year, month = map(int, raw.split("-"))
        start = date(year, month, 1)
    except ValueError:
        start = today.replace(day=1)
    if start.month == 12:
        end = date(start.year + 1, 1, 1)
    else:
        end = date(start.year, start.month + 1, 1)
    return start, end, start.strftime("%Y-%m")


def _records():
    start, end, month = _period()
    sales = Invoice.query.filter(Invoice.tax_mode == "gst", Invoice.invoice_date >= start, Invoice.invoice_date < end).order_by(Invoice.invoice_date).all()
    purchases = Purchase.query.filter(Purchase.tax_mode == "gst", Purchase.purchase_date >= start, Purchase.purchase_date < end).order_by(Purchase.purchase_date).all()
    output_tax = sum((item.tax_amount for item in sales), Decimal("0"))
    input_tax = sum((item.tax_amount for item in purchases), Decimal("0"))
    return start, end, month, sales, purchases, output_tax, input_tax


@bp.get("")
@login_required
def index():
    start, end, month, sales, purchases, output_tax, input_tax = _records()
    ledger = ([{"date": item.invoice_date, "type": "Output GST", "party": item.customer_name, "reference": item.invoice_number, "taxable": item.net_amount, "tax": item.tax_amount, "direction": "payable"} for item in sales] +
              [{"date": item.purchase_date, "type": "Input GST", "party": item.supplier_name, "reference": item.supplier_invoice_number or item.purchase_number, "taxable": item.taxable_amount, "tax": item.tax_amount, "direction": "credit"} for item in purchases])
    ledger.sort(key=lambda entry: entry["date"], reverse=True)
    return render_template("gst/index.html", month=month, start=start, sales=sales, purchases=purchases, output_tax=output_tax, input_tax=input_tax, net_tax=max(Decimal("0"), output_tax-input_tax), credit_balance=max(Decimal("0"), input_tax-output_tax), ledger=ledger)


@bp.get("/gstr-1.json")
@login_required
def gstr1_json():
    _, _, month, sales, _, output_tax, _ = _records()
    return jsonify({"return": "GSTR-1", "period": month, "summary": {"outward_tax": str(output_tax)}, "invoices": [{"invoice_number": item.invoice_number, "invoice_date": item.invoice_date.isoformat(), "recipient_name": item.customer_name, "taxable_value": str(item.net_amount), "tax_amount": str(item.tax_amount), "total": str(item.total)} for item in sales]})


@bp.get("/gstr-3b.json")
@login_required
def gstr3b_json():
    _, _, month, sales, purchases, output_tax, input_tax = _records()
    return jsonify({"return": "GSTR-3B", "period": month, "outward_supplies": {"count": len(sales), "tax_liability": str(output_tax)}, "eligible_itc": {"count": len(purchases), "input_tax_credit": str(input_tax)}, "net_tax_payable": str(max(Decimal("0"), output_tax-input_tax))})


@bp.get("/gstr-3b.csv")
@login_required
def gstr3b_csv():
    _, _, month, sales, purchases, output_tax, input_tax = _records()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["GSTR-3B", month])
    writer.writerow(["Section", "Records", "GST Amount"])
    writer.writerow(["Outward supplies / output tax", len(sales), output_tax])
    writer.writerow(["Eligible ITC / input tax", len(purchases), input_tax])
    writer.writerow(["Net GST payable", "", max(Decimal("0"), output_tax-input_tax)])
    return Response(stream.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=gstr-3b-{month}.csv"})


@bp.get("/gstr-1.csv")
@login_required
def gstr1_csv():
    _, _, month, sales, _, _, _ = _records()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["GSTR-1", month])
    writer.writerow(["Invoice No.", "Invoice Date", "Recipient", "Taxable Value", "GST", "Invoice Total"])
    for item in sales:
        writer.writerow([item.invoice_number, item.invoice_date.isoformat(), item.customer_name, item.net_amount, item.tax_amount, item.total])
    return Response(stream.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=gstr-1-{month}.csv"})
