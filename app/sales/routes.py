from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_
from werkzeug.utils import secure_filename
from xhtml2pdf import pisa

from app.extensions import db
from app.models import Customer, Invoice, ItemCatalog, Quotation, QuotationItem, SalesOrder
from app.settings.services import get_active_company
from app.sales.states import INDIAN_GST_STATES


bp = Blueprint("sales", __name__, url_prefix="/sales")
MONEY = Decimal("0.01")
ONES = ("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen")
TENS = ("", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety")


def _money(value):
    return Decimal(value).quantize(MONEY, rounding=ROUND_HALF_UP)


def _number(prefix, record_id):
    return f"{prefix}-{date.today().year}-{record_id:05d}"


def _under_thousand(value):
    words = []
    if value >= 100:
        words.extend((ONES[value // 100], "Hundred"))
        value %= 100
    if value >= 20:
        words.append(TENS[value // 10])
        value %= 10
    if value:
        words.append(ONES[value])
    return " ".join(words)


def _indian_number_words(value):
    parts = []
    for divisor, label in ((10_000_000, "Crore"), (100_000, "Lakh"), (1_000, "Thousand")):
        group, value = divmod(value, divisor)
        if group:
            parts.extend((_under_thousand(group), label))
    if value:
        parts.append(_under_thousand(value))
    return " ".join(parts) or "Zero"


def _amount_in_words(value):
    amount = _money(value)
    rupees = int(amount)
    paise = int((amount - Decimal(rupees)) * 100)
    result = f"INR {_indian_number_words(rupees)}"
    if paise:
        result += f" and {_indian_number_words(paise)} Paise"
    return f"{result} Only"



def _optional_date(form, field, label):
    value = form.get(field, "").strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"Enter a valid {label}.")


def _text(form, field):
    return form.get(field, "").strip() or None


def _quotation_values(form):
    customer_name = form.get("customer_name", "").strip()
    if not customer_name:
        raise ValueError("Customer name is required.")
    tax_mode = form.get("tax_mode", "gst").strip().lower()
    if tax_mode not in {"simple", "gst"}:
        raise ValueError("Choose Simple Sales or GST Sales.")
    customer_gstin = _text(form, "customer_gstin")
    if tax_mode == "gst" and not customer_gstin:
        raise ValueError("Customer GSTIN is required for GST Sales.")
    try:
        quotation_date = date.fromisoformat(form.get("quotation_date", ""))
    except ValueError:
        raise ValueError("Enter a valid quotation date.")
    valid_until = _optional_date(form, "valid_until", "expiry date")
    discount_mode = form.get("discount_mode", "percentage").strip().lower()
    if discount_mode not in {"percentage", "amount"}:
        raise ValueError("Choose a discount percentage or amount.")
    try:
        discount_value = _money(form.get("discount_value", "0") or "0")
    except (InvalidOperation, ValueError):
        raise ValueError("Discount must be a valid number.")
    if discount_value < 0:
        raise ValueError("Discount cannot be negative.")
    if tax_mode == "simple":
        tax_rate = Decimal("0")
    else:
        try:
            tax_rate = _money(form.get("tax_rate", "0") or "0")
        except (InvalidOperation, ValueError):
            raise ValueError("Tax rates must be valid numbers.")
        if tax_rate < 0 or tax_rate > 100:
            raise ValueError("Tax rates must be between 0 and 100.")
    cgst_rate = sgst_rate = Decimal("0")

    hsn_sac = form.get("hsn_sac", "").strip() or None
    descriptions = form.getlist("description[]")
    hsn_sacs = form.getlist("hsn_sac[]")
    hsn_sacs.extend([""] * (len(descriptions) - len(hsn_sacs)))
    units = form.getlist("unit[]")
    units.extend(["PCS"] * (len(descriptions) - len(units)))
    quantities = form.getlist("quantity[]")
    prices = form.getlist("unit_price[]")
    items = []
    for description, hsn_sac, quantity, price, unit in zip(descriptions, hsn_sacs, quantities, prices, units):
        description = description.strip()
        hsn_sac = hsn_sac.strip() or None
        unit = unit.strip() or "PCS"
        if not description and not quantity and not price:
            continue
        if not description:
            raise ValueError("Every quotation line needs a description.")
        try:
            quantity = _money(quantity)
            price = _money(price)
        except (InvalidOperation, ValueError):
            raise ValueError("Quantity and unit price must be valid numbers.")
        if quantity <= 0 or price < 0:
            raise ValueError("Quantity must be greater than zero and price cannot be negative.")
        if quantity != quantity.to_integral_value():
            raise ValueError("Quantity must be a whole number.")
        items.append((description, hsn_sac, quantity, price, _money(quantity * price), unit))
    if not items:
        raise ValueError("Add at least one quotation item.")
    subtotal = _money(sum((item[4] for item in items), Decimal("0")))
    if discount_mode == "percentage":
        if discount_value > 100:
            raise ValueError("Percentage discount cannot exceed 100%.")
        discount_amount = _money(subtotal * discount_value / Decimal("100"))
    else:
        if discount_value > subtotal:
            raise ValueError("Discount amount cannot exceed the subtotal.")
        discount_amount = discount_value
    net_amount = _money(subtotal - discount_amount)
    tax_amount = _money(net_amount * tax_rate / Decimal("100"))
    return {
        "customer_name": customer_name,
        "customer_email": form.get("customer_email", "").strip() or None,
        "customer_phone": form.get("customer_phone", "").strip() or None,
        "customer_address": _text(form, "customer_address"),
        "customer_gstin": customer_gstin,
        "customer_state": _text(form, "customer_state"),
        "customer_state_code": _text(form, "customer_state_code"),
        "shipping_name": _text(form, "shipping_name") or customer_name,
        "shipping_address": _text(form, "shipping_address"),
        "shipping_gstin": _text(form, "shipping_gstin"),
        "shipping_state": _text(form, "shipping_state"),
        "shipping_state_code": _text(form, "shipping_state_code"),
        "buyer_order_number": _text(form, "buyer_order_number"),
        "buyer_order_date": _optional_date(form, "buyer_order_date", "buyer order date"),
        "delivery_note": _text(form, "delivery_note"),
        "delivery_note_date": _optional_date(form, "delivery_note_date", "delivery note date"),
        "dispatch_doc_no": _text(form, "dispatch_doc_no"),
        "dispatched_through": _text(form, "dispatched_through"),
        "destination": _text(form, "destination"),
        "payment_terms": _text(form, "payment_terms"),
        "delivery_terms": _text(form, "delivery_terms"),
        "hsn_sac": hsn_sac,
        "quotation_date": quotation_date,
        "valid_until": valid_until,
        "discount_mode": discount_mode,
        "discount_value": discount_value,
        "discount_amount": discount_amount,
        "net_amount": net_amount,
        "tax_mode": tax_mode,
        "tax_rate": tax_rate,
        "cgst_rate": cgst_rate,
        "sgst_rate": sgst_rate,
        "subtotal": subtotal,
        "tax_amount": tax_amount,
        "total": _money(net_amount + tax_amount),
        "notes": form.get("notes", "").strip() or None,
        "items": items,
    }


def _save_customer(values):
    customer = Customer.query.filter(db.func.lower(Customer.name) == values["customer_name"].lower()).first()
    if not customer:
        customer = Customer(name=values["customer_name"])
        db.session.add(customer)
    for target, source in (
        ("email", "customer_email"), ("phone", "customer_phone"), ("billing_address", "customer_address"),
        ("gstin", "customer_gstin"), ("state", "customer_state"), ("state_code", "customer_state_code"),
        ("shipping_name", "shipping_name"), ("shipping_address", "shipping_address"),
        ("shipping_gstin", "shipping_gstin"), ("shipping_state", "shipping_state"), ("shipping_state_code", "shipping_state_code"),
    ):
        setattr(customer, target, values[source])
    return customer


def _save_items(items):
    for description, hsn_sac, quantity, price, amount, unit in items:
        item = ItemCatalog.query.filter(db.func.lower(ItemCatalog.description) == description.lower()).first()
        if not item:
            item = ItemCatalog(description=description)
            db.session.add(item)
        item.hsn_sac, item.unit, item.unit_price = hsn_sac, unit, price


@bp.get("")
@login_required
def index():
    search = request.args.get("q", "").strip()
    customer_name = request.args.get("customer", "").strip()
    status = request.args.get("status", "").strip()
    document_type = request.args.get("document", "all").strip()
    period = request.args.get("period", "all").strip()
    from_raw = request.args.get("from", "").strip()
    to_raw = request.args.get("to", "").strip()
    today = date.today()
    period_dates = {
        "today": (today, today),
        "week": (today - timedelta(days=today.weekday()), today),
        "month": (today.replace(day=1), today),
    }
    try:
        from_date = date.fromisoformat(from_raw) if from_raw else None
        to_date = date.fromisoformat(to_raw) if to_raw else None
    except ValueError:
        flash("Choose valid filter dates.", "error")
        from_date = to_date = None
    if period in period_dates:
        from_date, to_date = period_dates[period]
    elif period not in {"all", "custom"}:
        period = "all"
    if from_date and to_date and from_date > to_date:
        flash("The end date must be on or after the start date.", "error")
        from_date, to_date = to_date, from_date

    quotation_query = Quotation.query
    order_query = SalesOrder.query
    invoice_query = Invoice.query
    if customer_name:
        quotation_query = quotation_query.filter(Quotation.customer_name == customer_name)
        order_query = order_query.filter(SalesOrder.customer_name == customer_name)
        invoice_query = invoice_query.filter(Invoice.customer_name == customer_name)
    if search:
        term = f"%{search}%"
        quotation_query = quotation_query.filter(or_(Quotation.customer_name.ilike(term), Quotation.quotation_number.ilike(term)))
        order_query = order_query.filter(or_(SalesOrder.customer_name.ilike(term), SalesOrder.order_number.ilike(term)))
        invoice_query = invoice_query.filter(or_(Invoice.customer_name.ilike(term), Invoice.invoice_number.ilike(term)))
    if from_date:
        quotation_query = quotation_query.filter(Quotation.quotation_date >= from_date)
        order_query = order_query.filter(SalesOrder.order_date >= from_date)
        invoice_query = invoice_query.filter(Invoice.invoice_date >= from_date)
    if to_date:
        quotation_query = quotation_query.filter(Quotation.quotation_date <= to_date)
        order_query = order_query.filter(SalesOrder.order_date <= to_date)
        invoice_query = invoice_query.filter(Invoice.invoice_date <= to_date)
    if status:
        quotation_query = quotation_query.filter(Quotation.status == status)
        order_query = order_query.filter(SalesOrder.status == status)
        invoice_query = invoice_query.filter(Invoice.status == status)

    quotation_query = quotation_query.order_by(Quotation.quotation_date.desc(), Quotation.id.desc())
    quotations = quotation_query.all()
    quotation_page = quotation_query.paginate(
        page=request.args.get("page", 1, type=int),
        per_page=6,
        error_out=False,
    )
    rejected_quotations = len([quotation for quotation in quotations if quotation.status == "rejected"])
    orders = order_query.order_by(SalesOrder.order_date.desc(), SalesOrder.id.desc()).all()
    invoices = invoice_query.order_by(Invoice.invoice_date.desc(), Invoice.id.desc()).all()
    return render_template(
        "sales/index.html", quotations=quotations, quotation_page=quotation_page,
        rejected_quotations=rejected_quotations, orders=orders, invoices=invoices,
        customers=Customer.query.order_by(Customer.name).all(), selected_customer=customer_name,
        selected_status=status, document_type=document_type, period=period,
        show_quotes=document_type in {"all", "quotation"},
        show_orders=document_type in {"all", "order"},
        show_invoices=document_type in {"all", "invoice"},
    )


@bp.get("/customers/suggestions")
@login_required
def customer_suggestions():
    query = request.args.get("q", "").strip()
    if len(query) < 1:
        return jsonify([])
    customers = Customer.query.filter(Customer.name.ilike(f"%{query}%")).order_by(Customer.name).limit(8).all()
    return jsonify([{
        "name": customer.name, "email": customer.email, "phone": customer.phone,
        "customer_address": customer.billing_address, "customer_gstin": customer.gstin,
        "customer_state": customer.state, "customer_state_code": customer.state_code,
        "shipping_name": customer.shipping_name, "shipping_address": customer.shipping_address,
        "shipping_gstin": customer.shipping_gstin, "shipping_state": customer.shipping_state,
        "shipping_state_code": customer.shipping_state_code,
    } for customer in customers])


@bp.get("/items/suggestions")
@login_required
def item_suggestions():
    query = request.args.get("q", "").strip()
    if len(query) < 1:
        return jsonify([])
    items = ItemCatalog.query.filter(ItemCatalog.description.ilike(f"%{query}%")).order_by(ItemCatalog.description).limit(8).all()
    return jsonify([{"description": item.description, "hsn_sac": item.hsn_sac, "unit": item.unit, "unit_price": str(item.unit_price)} for item in items])


@bp.route("/quotations/new", methods=["GET", "POST"])
@login_required
def new_quotation():
    company = get_active_company()
    if request.method == "POST":
        try:
            values = _quotation_values(request.form)
            quotation = Quotation(quotation_number="pending", created_by=current_user.id, **{k: v for k, v in values.items() if k != "items"})
            db.session.add(quotation)
            _save_customer(values)
            _save_items(values["items"])
            db.session.flush()
            quotation.quotation_number = _number("QT", quotation.id)
            for description, hsn_sac, quantity, price, amount, unit in values["items"]:
                quotation.items.append(QuotationItem(description=description, hsn_sac=hsn_sac, unit=unit, quantity=quantity, unit_price=price, amount=amount))
            db.session.commit()
            flash("Quotation created successfully.", "success")
            return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
        except ValueError as exc:
            db.session.rollback()
            flash(str(exc), "error")
    today = date.today()
    validity = company.documents.quotation_validity_days if company and company.documents else 15
    return render_template("sales/quotation_form.html", quotation=None, today=today, default_valid_until=today + timedelta(days=validity), item_count=1, indian_states=INDIAN_GST_STATES)


@bp.route("/quotations/<int:quotation_id>/edit", methods=["GET", "POST"])
@login_required
def edit_quotation(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    if quotation.status != "draft" or quotation.sales_order or quotation.invoice:
        flash("Only draft quotations can be edited.", "error")
        return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
    company = get_active_company()
    if request.method == "POST":
        try:
            values = _quotation_values(request.form)
            for field in ("customer_name", "customer_email", "customer_phone", "customer_address", "customer_gstin", "customer_state", "customer_state_code", "shipping_name", "shipping_address", "shipping_gstin", "shipping_state", "shipping_state_code", "buyer_order_number", "buyer_order_date", "delivery_note", "delivery_note_date", "dispatch_doc_no", "dispatched_through", "destination", "payment_terms", "delivery_terms", "hsn_sac", "quotation_date", "valid_until", "discount_mode", "discount_value", "discount_amount", "net_amount", "tax_mode", "tax_rate", "subtotal", "tax_amount", "total", "notes"):
                setattr(quotation, field, values[field])
            _save_customer(values)
            _save_items(values["items"])
            quotation.cgst_rate = quotation.sgst_rate = Decimal("0")
            quotation.items.clear()
            for description, hsn_sac, quantity, price, amount, unit in values["items"]:
                quotation.items.append(QuotationItem(description=description, hsn_sac=hsn_sac, unit=unit, quantity=quantity, unit_price=price, amount=amount))
            db.session.commit()
            flash("Quotation updated successfully.", "success")
            return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
        except ValueError as exc:
            db.session.rollback()
            flash(str(exc), "error")
    today = date.today()
    validity = company.documents.quotation_validity_days if company and company.documents else 15
    item_count = max(1, len(quotation.items), len(request.form.getlist("description[]")))
    return render_template("sales/quotation_form.html", quotation=quotation, today=today, default_valid_until=today + timedelta(days=validity), item_count=item_count, indian_states=INDIAN_GST_STATES)


@bp.get("/quotations/<int:quotation_id>")
@login_required
def quotation_detail(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    return render_template("sales/quotation_detail.html", quotation=quotation)


def _format_indian(amount, decimals=2):
    if amount is None or amount == "":
        return ""
    dec = Decimal(str(amount))
    s = f"{dec:.{decimals}f}"
    int_part, _, frac_part = s.partition(".")
    is_negative = int_part.startswith("-")
    if is_negative:
        int_part = int_part[1:]
    if len(int_part) > 3:
        last3 = int_part[-3:]
        rest = int_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        groups.reverse()
        int_formatted = ",".join(groups) + "," + last3
    else:
        int_formatted = int_part
    if is_negative:
        int_formatted = "-" + int_formatted
    return f"{int_formatted}.{frac_part}" if decimals > 0 else int_formatted


def _document_context(document_type, document, company):
    quotation = document if document_type == "quotation" else document.quotation
    address = company.address if company else None
    tax = company.tax if company else None
    financial = company.financial if company else None
    bank = None
    if company and company.bank_accounts:
        bank = next((b for b in company.bank_accounts if b.is_default), company.bank_accounts[0])
    bank_account = bank

    company_name = company.name if (company and company.name) else "JS ENTERPRISE"
    # A sales document must use the business profile, not example supplier data.
    # Keep unset profile fields empty so they are not mistaken for real details.
    company_addr1 = address.address_line_1 if (address and address.address_line_1) else ""
    company_addr2 = address.address_line_2 if (address and address.address_line_2) else ""
    company_city = address.city if (address and address.city) else ""
    company_state = address.state if (address and address.state) else ""
    company_state_code = str(address.state_code if (address and address.state_code) else "")
    company_gstin = tax.tax_registration_number if (tax and tax.tax_registration_number) else ""

    customer_state_code = str(quotation.customer_state_code or "").strip()
    if not customer_state_code and quotation.customer_gstin and len(quotation.customer_gstin) >= 2 and quotation.customer_gstin[:2].isdigit():
        customer_state_code = quotation.customer_gstin[:2]
    customer_state = quotation.customer_state or "West Bengal"
    if not customer_state_code:
        customer_state_code = "19"

    is_interstate = bool(customer_state_code and company_state_code and customer_state_code != company_state_code)

    items = quotation.items if quotation else []
    total_quantity = sum((item.quantity for item in items), Decimal("0"))

    tax_rate = document.tax_rate or Decimal("0")
    tax_amount = document.tax_amount or Decimal("0")
    net_amount = document.net_amount or Decimal("0")

    if document.tax_mode == "gst" and tax_rate > 0:
        if is_interstate:
            cgst_rate = Decimal("0")
            sgst_rate = Decimal("0")
            cgst_amount = Decimal("0")
            sgst_amount = Decimal("0")
            igst_rate = tax_rate
            igst_amount = tax_amount
        else:
            cgst_rate = (tax_rate / Decimal("2")).quantize(Decimal("0.01"))
            sgst_rate = (tax_rate / Decimal("2")).quantize(Decimal("0.01"))
            cgst_amount = (tax_amount / Decimal("2")).quantize(Decimal("0.01"))
            sgst_amount = tax_amount - cgst_amount
            igst_rate = Decimal("0")
            igst_amount = Decimal("0")
    else:
        cgst_rate = Decimal("0")
        sgst_rate = Decimal("0")
        cgst_amount = Decimal("0")
        sgst_amount = Decimal("0")
        igst_rate = Decimal("0")
        igst_amount = Decimal("0")

    round_total = document.total.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    round_off = _money(round_total - document.total)

    hsn_map = {}
    for item in items:
        code = item.hsn_sac or quotation.hsn_sac or "72109090"
        if code not in hsn_map:
            hsn_map[code] = {
                "hsn_sac": code,
                "taxable_value": Decimal("0"),
                "cgst_rate": cgst_rate,
                "cgst_amount": Decimal("0"),
                "sgst_rate": sgst_rate,
                "sgst_amount": Decimal("0"),
                "igst_rate": igst_rate,
                "igst_amount": Decimal("0"),
                "total_tax": Decimal("0"),
            }
        hsn_map[code]["taxable_value"] += item.amount

    if document.subtotal and document.discount_amount and document.discount_amount > 0 and hsn_map:
        ratio = document.net_amount / document.subtotal
        for group in hsn_map.values():
            group["taxable_value"] = _money(group["taxable_value"] * ratio)

    for group in hsn_map.values():
        if document.tax_mode == "gst":
            if is_interstate:
                group["igst_amount"] = _money(group["taxable_value"] * igst_rate / Decimal("100"))
                group["total_tax"] = group["igst_amount"]
            else:
                group["cgst_amount"] = _money(group["taxable_value"] * cgst_rate / Decimal("100"))
                group["sgst_amount"] = _money(group["taxable_value"] * sgst_rate / Decimal("100"))
                group["total_tax"] = group["cgst_amount"] + group["sgst_amount"]

    hsn_summary = list(hsn_map.values())
    if not hsn_summary:
        hsn_summary = [{
            "hsn_sac": quotation.hsn_sac or "72109090",
            "taxable_value": net_amount,
            "cgst_rate": cgst_rate,
            "cgst_amount": cgst_amount,
            "sgst_rate": sgst_rate,
            "sgst_amount": sgst_amount,
            "igst_rate": igst_rate,
            "igst_amount": igst_amount,
            "total_tax": tax_amount,
        }]

    tax_breakdown = hsn_summary

    if document_type == "road_challan":
        doc_title = "Road Challan"
    elif document_type == "invoice" or (hasattr(quotation, "invoice") and quotation.invoice):
        doc_title = "JOB BILL / GST INVOICE"
    elif document_type == "quotation":
        doc_title = "QUOTATION"
    else:
        doc_title = "SALES ORDER"

    doc_number = document.invoice_number if document_type in ("invoice", "road_challan") else (quotation.invoice.invoice_number if (hasattr(quotation, "invoice") and quotation.invoice) else (document.quotation_number if document_type == "quotation" else document.order_number))
    doc_date = document.invoice_date if document_type in ("invoice", "road_challan") else (quotation.invoice.invoice_date if (hasattr(quotation, "invoice") and quotation.invoice) else (document.quotation_date if document_type == "quotation" else document.order_date))

    copy_label_raw = request.args.get("copy", "").strip().upper()
    copy_label = copy_label_raw if copy_label_raw in {"BUYER", "CONSIGNEE", "TRANSPORTER", "SUPPLIER", "ORIGINAL", "DUPLICATE", "TRIPLICATE"} else "BUYER"

    return {
        "document_type": document_type,
        "title": doc_title,
        "copy_label": copy_label,
        "auto_print": request.args.get("print") == "1",
        "number": doc_number,
        "document_date": doc_date,
        "due_date": None if document_type == "quotation" else getattr(document, "due_date", None),
        "valid_until": quotation.valid_until,
        "customer_name": quotation.customer_name,
        "customer_email": quotation.customer_email,
        "customer_phone": quotation.customer_phone,
        "customer_address": quotation.customer_address,
        "customer_gstin": quotation.customer_gstin,
        "customer_state": customer_state,
        "customer_state_code": customer_state_code,
        "shipping_name": quotation.shipping_name or quotation.customer_name,
        "shipping_address": quotation.shipping_address or quotation.customer_address,
        "shipping_gstin": quotation.shipping_gstin or quotation.customer_gstin,
        "shipping_state": quotation.shipping_state or customer_state,
        "shipping_state_code": quotation.shipping_state_code or customer_state_code,
        "buyer_order_number": quotation.buyer_order_number,
        "buyer_order_date": quotation.buyer_order_date,
        "delivery_note": quotation.delivery_note,
        "delivery_note_date": quotation.delivery_note_date,
        "dispatch_doc_no": quotation.dispatch_doc_no,
        "dispatched_through": quotation.dispatched_through,
        "destination": quotation.destination,
        "payment_terms": quotation.payment_terms,
        "delivery_terms": quotation.delivery_terms,
        "hsn_sac": quotation.hsn_sac,
        "items": items,
        "total_quantity": total_quantity,
        "subtotal": document.subtotal,
        "discount_mode": document.discount_mode,
        "discount_value": document.discount_value,
        "discount_amount": document.discount_amount,
        "net_amount": net_amount,
        "tax_rate": tax_rate,
        "tax_mode": document.tax_mode,
        "is_interstate": is_interstate,
        "cgst_rate": cgst_rate,
        "sgst_rate": sgst_rate,
        "cgst_amount": cgst_amount,
        "sgst_amount": sgst_amount,
        "igst_rate": igst_rate,
        "igst_amount": igst_amount,
        "tax_amount": tax_amount,
        "round_off": round_off,
        "hsn_summary": hsn_summary,
        "tax_breakdown": tax_breakdown,
        "total": document.total,
        "notes": quotation.notes,
        "company": company,
        "company_name": company_name,
        "company_addr1": company_addr1,
        "company_addr2": company_addr2,
        "company_city": company_city,
        "company_state": company_state,
        "company_state_code": company_state_code,
        "company_gstin": company_gstin,
        "bank": bank,
        "bank_account": bank_account,
        "address": address,
        "tax": tax,
        "financial": financial,
        "fmt": _format_indian,
        "amount_words": _amount_in_words(document.total if document_type in ("invoice", "road_challan") else quotation.total),
        "tax_amount_words": _amount_in_words(document.tax_amount if document_type in ("invoice", "road_challan") else quotation.tax_amount),
    }



@bp.get("/quotations/<int:quotation_id>/print")
@login_required
def quotation_print(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    return render_template("sales/document.html", **_document_context("quotation", quotation, get_active_company()))


def _document_pdf_response(document_type, document):
    context = _document_context(document_type, document, get_active_company())
    logo_path = context["company"].logo_path if context["company"] and context["company"].logo_path else "images/js-enterprise-logo.png"
    logo_file = Path(current_app.static_folder, logo_path).resolve()
    if logo_file.is_file():
        context["company_logo_uri"] = logo_file.as_uri()
    context["pdf_mode"] = True
    document_styles = Path(current_app.static_folder, "css", "document_print.css").read_text(encoding="utf-8")
    context["pdf_styles"] = document_styles + """
      @page { size: A4 portrait; margin: 8mm; }
      .sheet { width: 194mm !important; min-height: 0 !important; margin: 0 !important; }
      .bottom-section { height: 75mm !important; min-height: 75mm !important; }
    """

    html = render_template("sales/document.html", **context)
    pdf = BytesIO()
    result = pisa.CreatePDF(html, dest=pdf, encoding="utf-8")
    if result.err:
        current_app.logger.error("Could not render %s PDF: %s", document_type, result.err)
        return ("The PDF could not be generated.", 500)
    pdf.seek(0)
    filename = secure_filename(f"{context['number']}.pdf") or f"{document_type}.pdf"
    return send_file(
        pdf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
        max_age=0,
    )


@bp.get("/quotations/<int:quotation_id>/pdf")
@login_required
def quotation_pdf(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    return _document_pdf_response("quotation", quotation)


@bp.get("/invoices/<int:invoice_id>")
@login_required
def invoice_detail(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return render_template("sales/document.html", **_document_context("invoice", invoice, get_active_company()))


@bp.get("/invoices/<int:invoice_id>/pdf")
@login_required
def invoice_pdf(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return _document_pdf_response("invoice", invoice)


@bp.get("/invoices/<int:invoice_id>/road-challan")
@login_required
def road_challan_detail(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return render_template("sales/document.html", **_document_context("road_challan", invoice, get_active_company()))


@bp.get("/orders/<int:order_id>/print")
@login_required
def order_print(order_id):
    order = SalesOrder.query.get_or_404(order_id)
    return render_template("sales/document.html", **_document_context("order", order, get_active_company()))


@bp.post("/quotations/<int:quotation_id>/convert-order")
@login_required
def convert_to_order(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    if quotation.status == "rejected":
        flash("A rejected quotation cannot be confirmed.", "error")
        return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
    if quotation.sales_order:
        if not quotation.invoice:
            _create_invoice_for_quotation(quotation)
            quotation.status = "invoiced"
            db.session.commit()
        return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
    order = SalesOrder(order_number="pending", quotation=quotation, customer_name=quotation.customer_name, order_date=date.today(), status="confirmed", subtotal=quotation.subtotal, discount_mode=quotation.discount_mode, discount_value=quotation.discount_value, discount_amount=quotation.discount_amount, net_amount=quotation.net_amount, tax_mode=quotation.tax_mode, tax_rate=quotation.tax_rate, cgst_rate=Decimal("0"), sgst_rate=Decimal("0"), tax_amount=quotation.tax_amount, total=quotation.total, notes=quotation.notes, created_by=current_user.id)
    db.session.add(order)
    db.session.flush()
    order.order_number = _number("SO", order.id)
    _create_invoice_for_quotation(quotation, order)
    quotation.status = "invoiced"
    db.session.commit()
    flash("Quotation confirmed. Sales order and invoice created. Quotation converted to sales order.", "success")
    return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))


@bp.post("/quotations/<int:quotation_id>/reject")
@login_required
def reject_quotation(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    if quotation.sales_order:
        flash("A quotation with a sales order cannot be rejected.", "error")
        return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
    quotation.status = "rejected"
    db.session.commit()
    flash("Quotation rejected.", "success")
    return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))


@bp.post("/quotations/<int:quotation_id>/create-invoice")
@login_required
def create_invoice(quotation_id):
    quotation = Quotation.query.get_or_404(quotation_id)
    if quotation.invoice:
        flash("Quotation converted to invoice.", "success")
        return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))
    _create_invoice_for_quotation(quotation)
    quotation.status = "invoiced"
    db.session.commit()
    flash("Quotation converted to invoice.", "success")
    return redirect(url_for("sales.quotation_detail", quotation_id=quotation.id))


def _create_invoice_for_quotation(quotation, sales_order=None):
    company = get_active_company()
    due_days = company.financial.invoice_due_days if company and company.financial else 15
    invoice = Invoice(invoice_number="pending", quotation=quotation, sales_order=sales_order or quotation.sales_order, customer_name=quotation.customer_name, invoice_date=date.today(), due_date=date.today() + timedelta(days=due_days), status="issued", subtotal=quotation.subtotal, discount_mode=quotation.discount_mode, discount_value=quotation.discount_value, discount_amount=quotation.discount_amount, net_amount=quotation.net_amount, tax_mode=quotation.tax_mode, tax_rate=quotation.tax_rate, cgst_rate=Decimal("0"), sgst_rate=Decimal("0"), tax_amount=quotation.tax_amount, total=quotation.total, notes=quotation.notes, created_by=current_user.id)
    db.session.add(invoice)
    db.session.flush()
    invoice.invoice_number = _number("INV", invoice.id)
    return invoice
