from datetime import date
from decimal import Decimal
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_
from app.extensions import db
from app.models import CreditSale, Expense, ExpenseCategory
from app.expenses.services import form_data, save_transaction

bp = Blueprint("expenses", __name__, url_prefix="/expenses")

@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    categories, labours, projects = form_data()
    if request.method == "POST":
        try:
            _, credit = save_transaction(request.form, current_user.id)
            label = "Credit sale" if credit else "Expense"
            return render_template("expenses/success.html", label=label)
        except ValueError as exc: flash(str(exc), "error")
    return render_template("expenses/new.html", categories=categories, labours=labours, projects=projects, today=date.today().isoformat())

@bp.get("/history")
@login_required
def history():
    query = Expense.query.join(ExpenseCategory)
    search = request.args.get("q", "").strip(); category = request.args.get("category", "")
    project_id = request.args.get("project_id", type=int)
    from_raw = request.args.get("from", "").strip()
    to_raw = request.args.get("to", "").strip()
    try:
        from_date = date.fromisoformat(from_raw) if from_raw else None
        to_date = date.fromisoformat(to_raw) if to_raw else None
    except ValueError:
        flash("Choose valid filter dates.", "error")
        from_date = to_date = None
    if from_date and to_date and from_date > to_date:
        flash("The end date must be on or after the start date.", "error")
        from_date, to_date = to_date, from_date
    if category: query = query.filter(ExpenseCategory.code == category)
    if project_id: query = query.filter(Expense.project_id == project_id)
    if search: query = query.filter(or_(ExpenseCategory.name.ilike(f"%{search}%"), Expense.purpose.ilike(f"%{search}%"), Expense.product_name.ilike(f"%{search}%"), Expense.supplier_name.ilike(f"%{search}%")))
    if from_date: query = query.filter(Expense.expense_date >= from_date)
    if to_date: query = query.filter(Expense.expense_date <= to_date)
    page = query.order_by(Expense.expense_date.desc(), Expense.id.desc()).paginate(page=request.args.get("page", 1, type=int), per_page=15, error_out=False)
    total = sum((x.amount for x in query.with_entities(Expense.amount).all()), Decimal("0"))
    return render_template("expenses/history.html", page=page, total=total, categories=ExpenseCategory.query.order_by(ExpenseCategory.display_order).all())

@bp.get("/credit-sales")
@login_required
def credit_sales():
    query = CreditSale.query
    search = request.args.get("q", "").strip()
    from_raw = request.args.get("from", "").strip()
    to_raw = request.args.get("to", "").strip()
    try:
        from_date = date.fromisoformat(from_raw) if from_raw else None
        to_date = date.fromisoformat(to_raw) if to_raw else None
    except ValueError:
        flash("Choose valid filter dates.", "error")
        from_date = to_date = None
    if from_date and to_date and from_date > to_date:
        flash("The end date must be on or after the start date.", "error")
        from_date, to_date = to_date, from_date
    if search:
        query = query.filter(CreditSale.customer_name.ilike(f"%{search}%"))
    if from_date:
        query = query.filter(CreditSale.sale_date >= from_date)
    if to_date:
        query = query.filter(CreditSale.sale_date <= to_date)
    page = query.order_by(CreditSale.sale_date.desc(), CreditSale.id.desc()).paginate(
        page=request.args.get("page", 1, type=int), per_page=15, error_out=False
    )
    total = sum((sale.amount for sale in query.with_entities(CreditSale.amount).all()), Decimal("0"))
    return render_template("expenses/credit_sales.html", page=page, total=total)
