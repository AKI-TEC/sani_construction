from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from app.extensions import db
from app.models import Purchase

bp = Blueprint("purchases", __name__, url_prefix="/purchases")
MONEY = Decimal("0.01")


def _money(value):
    return Decimal(value).quantize(MONEY, rounding=ROUND_HALF_UP)


@bp.get("")
@login_required
def index():
    search = request.args.get("q", "").strip()
    supplier = request.args.get("supplier", "").strip()
    tax_mode = request.args.get("tax_mode", "").strip()
    tax_rate = request.args.get("tax_rate", "").strip()
    period = request.args.get("period", "all").strip()
    from_raw, to_raw = request.args.get("from", "").strip(), request.args.get("to", "").strip()
    today = date.today()
    try:
        from_date = date.fromisoformat(from_raw) if from_raw else None
        to_date = date.fromisoformat(to_raw) if to_raw else None
    except ValueError:
        flash("Choose valid filter dates.", "error")
        from_date = to_date = None
    if period == "today": from_date = to_date = today
    elif period == "week": from_date, to_date = today - timedelta(days=today.weekday()), today
    elif period == "month": from_date, to_date = today.replace(day=1), today
    elif period not in {"all", "custom"}: period = "all"
    if from_date and to_date and from_date > to_date:
        flash("The end date must be on or after the start date.", "error")
        from_date, to_date = to_date, from_date
    query = Purchase.query
    if search:
        term = f"%{search}%"
        query = query.filter(or_(Purchase.supplier_name.ilike(term), Purchase.purchase_number.ilike(term), Purchase.supplier_invoice_number.ilike(term)))
    if supplier: query = query.filter(Purchase.supplier_name == supplier)
    if tax_mode in {"gst", "simple"}: query = query.filter(Purchase.tax_mode == tax_mode)
    if tax_rate in {"0", "5", "12", "18", "28"}: query = query.filter(Purchase.tax_rate == Decimal(tax_rate))
    if from_date: query = query.filter(Purchase.purchase_date >= from_date)
    if to_date: query = query.filter(Purchase.purchase_date <= to_date)
    query = query.order_by(Purchase.purchase_date.desc(), Purchase.id.desc())
    purchases = query.all()
    purchase_page = query.paginate(page=request.args.get("page", 1, type=int), per_page=10, error_out=False)
    gst_total = sum((item.tax_amount for item in purchases if item.tax_mode == "gst"), Decimal("0"))
    total = sum((item.total for item in purchases), Decimal("0"))
    gst_purchases = [item for item in purchases if item.tax_mode == "gst"]
    suppliers = [name for (name,) in db.session.query(Purchase.supplier_name).distinct().order_by(Purchase.supplier_name).all()]
    return render_template("purchases/index.html", purchases=purchases, purchase_page=purchase_page, gst_total=gst_total, total=total, gst_purchases=gst_purchases, simple_count=len(purchases) - len(gst_purchases), suppliers=suppliers, selected_supplier=supplier, selected_tax_mode=tax_mode, selected_tax_rate=tax_rate, period=period)


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        try:
            supplier_name = request.form.get("supplier_name", "").strip()
            if not supplier_name:
                raise ValueError("Supplier name is required.")
            purchase_date = date.fromisoformat(request.form.get("purchase_date", ""))
            tax_mode = request.form.get("tax_mode", "gst")
            if tax_mode not in {"gst", "simple"}:
                raise ValueError("Choose GST or Simple purchase.")
            taxable_amount = _money(request.form.get("taxable_amount", "0"))
            tax_rate = _money(request.form.get("tax_rate", "0")) if tax_mode == "gst" else Decimal("0")
            if taxable_amount < 0 or tax_rate < 0 or tax_rate > 100:
                raise ValueError("Enter a valid taxable amount and GST rate.")
            tax_amount = _money(taxable_amount * tax_rate / Decimal("100"))
            purchase = Purchase(
                purchase_number="pending", supplier_name=supplier_name,
                supplier_gstin=request.form.get("supplier_gstin", "").strip().upper() or None,
                supplier_state_code=request.form.get("supplier_state_code", "").strip() or None,
                supplier_invoice_number=request.form.get("supplier_invoice_number", "").strip() or None,
                purchase_date=purchase_date, tax_mode=tax_mode, taxable_amount=taxable_amount,
                tax_rate=tax_rate, tax_amount=tax_amount, total=_money(taxable_amount + tax_amount),
                notes=request.form.get("notes", "").strip() or None, created_by=current_user.id,
            )
            db.session.add(purchase)
            db.session.flush()
            purchase.purchase_number = f"PUR-{purchase_date.year}-{purchase.id:05d}"
            db.session.commit()
            flash("Purchase recorded successfully.", "success")
            return redirect(url_for("purchases.index"))
        except (ValueError, InvalidOperation):
            db.session.rollback()
            flash("Enter valid purchase details.", "error")
    return render_template("purchases/form.html", today=date.today())
