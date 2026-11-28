from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.extensions import db
from app.models import CreditSale, Expense, ExpenseCategory, Invoice, LabourPayment

bp = Blueprint("accounting", __name__, url_prefix="/accounting")


def _date_range():
    today = date.today()
    first_day = today.replace(day=1)
    period = request.args.get("period", "month")
    if period == "today": default_start, default_end = today, today
    elif period == "week": default_start, default_end = today - timedelta(days=today.weekday()), today
    elif period == "all": default_start, default_end = date(2000, 1, 1), today
    else: default_start, default_end = first_day, today
    from_value = request.args.get("from", default_start.isoformat())
    to_value = request.args.get("to", default_end.isoformat())
    try:
        start = date.fromisoformat(from_value)
    except ValueError:
        start, from_value = first_day, first_day.isoformat()
    try:
        end = date.fromisoformat(to_value)
    except ValueError:
        end, to_value = today, today.isoformat()
    if start > end:
        start, end = end, start
        from_value, to_value = start.isoformat(), end.isoformat()
    return start, end, from_value, to_value, period


def _money(value):
    return value if isinstance(value, Decimal) else Decimal(value or 0)


@bp.get("")
@login_required
def index():
    start, end, from_value, to_value, period = _date_range()
    category_id = request.args.get("category_id", type=int)
    source = request.args.get("source", "all")
    invoice_status = request.args.get("invoice_status", "")
    expense_query = Expense.query.join(ExpenseCategory).filter(Expense.expense_date >= start, Expense.expense_date <= end)
    if category_id: expense_query = expense_query.filter(Expense.category_id == category_id)
    expenses = (expense_query
                .order_by(Expense.expense_date.desc(), Expense.id.desc()).all())
    unlinked_labour_payments = (LabourPayment.query.filter(LabourPayment.expense_id.is_(None), LabourPayment.payment_date >= start, LabourPayment.payment_date <= end)
                                .order_by(LabourPayment.payment_date.desc(), LabourPayment.id.desc()).all())
    credit_sales = CreditSale.query.filter(CreditSale.sale_date >= start, CreditSale.sale_date <= end).order_by(CreditSale.sale_date.desc(), CreditSale.id.desc()).all()
    invoice_query = Invoice.query.filter(Invoice.invoice_date >= start, Invoice.invoice_date <= end)
    if invoice_status: invoice_query = invoice_query.filter(Invoice.status == invoice_status)
    invoices = invoice_query.order_by(Invoice.invoice_date.desc(), Invoice.id.desc()).all()
    if source == "expenses": credit_sales, invoices, unlinked_labour_payments = [], [], []
    elif source == "invoices": expenses, credit_sales, unlinked_labour_payments = [], [], []
    elif source == "credit_sales": expenses, invoices, unlinked_labour_payments = [], [], []
    elif source == "labour": expenses, credit_sales, invoices = [], [], []
    expense_total = sum((_money(item.amount) for item in expenses), Decimal("0")) + sum((_money(item.amount) for item in unlinked_labour_payments), Decimal("0"))
    credit_total = sum((_money(item.amount) for item in credit_sales), Decimal("0"))
    invoice_total = sum((_money(item.total) for item in invoices), Decimal("0"))
    income_total = credit_total + invoice_total
    net_total = income_total - expense_total
    outstanding = sum((_money(item.total) for item in Invoice.query.filter(Invoice.status != "paid").all()), Decimal("0"))
    unpaid_invoices = Invoice.query.filter(Invoice.status != "paid").order_by(Invoice.due_date.asc(), Invoice.invoice_date.asc()).all()
    category_totals = defaultdict(lambda: Decimal("0"))
    for item in expenses:
        category_totals[item.category.name if item.category else "Uncategorised"] += _money(item.amount)
    if unlinked_labour_payments:
        category_totals["Labour Payment"] += sum((_money(item.amount) for item in unlinked_labour_payments), Decimal("0"))
    categories = sorted(category_totals.items(), key=lambda pair: pair[1], reverse=True)
    max_category = categories[0][1] if categories else Decimal("0")
    ledger = []
    ledger.extend({"date": item.expense_date, "type": "Expense", "party": item.supplier_name or item.purpose or item.category.name, "reference": item.category.name, "amount": _money(item.amount), "direction": "out"} for item in expenses)
    ledger.extend({"date": item.payment_date, "type": "Labour payment", "party": item.labour.name, "reference": item.payment_type, "amount": _money(item.amount), "direction": "out"} for item in unlinked_labour_payments)
    ledger.extend({"date": item.sale_date, "type": "Credit sale", "party": item.customer_name, "reference": "Credit sale", "amount": _money(item.amount), "direction": "in"} for item in credit_sales)
    ledger.extend({"date": item.invoice_date, "type": "Invoice", "party": item.customer_name, "reference": item.invoice_number, "amount": _money(item.total), "direction": "in"} for item in invoices)
    ledger.sort(key=lambda item: item["date"], reverse=True)
    return render_template("accounting/index.html", start=start, end=end, from_value=from_value, to_value=to_value, period=period, selected_source=source, selected_category_id=category_id, selected_invoice_status=invoice_status, expense_categories=ExpenseCategory.query.order_by(ExpenseCategory.display_order).all(), expenses=expenses + unlinked_labour_payments, ledger=ledger[:12], expense_total=expense_total, income_total=income_total, credit_total=credit_total, invoice_total=invoice_total, net_total=net_total, outstanding=outstanding, unpaid_invoices=unpaid_invoices, categories=categories, max_category=max_category)


@bp.post("/invoices/<int:invoice_id>/receive-payment")
@login_required
def receive_payment(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    if invoice.status == "paid":
        flash(f"{invoice.invoice_number} is already marked as paid.", "error")
    else:
        invoice.status = "paid"
        db.session.commit()
        flash(f"Payment received for {invoice.invoice_number}.", "success")
    return redirect(url_for("accounting.index"))
