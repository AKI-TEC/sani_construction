import calendar
import os
from datetime import date, timedelta
from decimal import Decimal
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required
from flask_login import current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import Attendance, Expense, ExpenseCategory, Labour, LabourPayment, Project
from sqlalchemy import or_
from app.labour.services import create_labour, delete_labour, employee_id_preview, update_labour
from app.attendance.services import WORK_TIMES

bp = Blueprint("labour", __name__, url_prefix="/labour")

@bp.get("")
@login_required
def index():
    search = request.args.get("q", "").strip()
    # Pre-Phase-2 reference rows may not yet have an employee ID. They remain
    # in the database for existing Expense foreign keys, but only complete
    # Labour profiles can appear in the clickable directory.
    query = Labour.query.filter(Labour.employee_id.isnot(None))
    if search:
        query = query.filter((Labour.name.ilike(f"%{search}%")) | (Labour.employee_id.ilike(f"%{search}%")))
    labours = query.order_by(Labour.employee_id.asc()).all()
    return render_template("labour/index.html", labours=labours, search=search)

def _save_labour_photo(labour, upload):
    if not upload or not upload.filename:
        return
    if upload.mimetype not in ("image/png", "image/jpeg", "image/webp"):
        raise ValueError("Labour image must be PNG, JPG, or WebP.")
    filename = f"labour_{labour.employee_id}_{secure_filename(upload.filename)}"
    path = os.path.join(bp.root_path, "..", "static", "uploads")
    os.makedirs(path, exist_ok=True)
    upload.save(os.path.join(path, filename))
    labour.photo_path = "uploads/" + filename
    db.session.commit()


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        try:
            upload = request.files.get("photo")
            if upload and upload.filename and upload.mimetype not in ("image/png", "image/jpeg", "image/webp"):
                raise ValueError("Labour image must be PNG, JPG, or WebP.")
            labour = create_labour(request.form)
            _save_labour_photo(labour, upload)
            flash("Labour registered successfully!", "success")
            return redirect(url_for("labour.detail", employee_id=labour.employee_id))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("labour/form.html", labour=None, employee_id=employee_id_preview())

@bp.get("/<string:employee_id>")
@login_required
def detail(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    return render_template("labour/detail.html", labour=labour)


def _month_range(raw_month):
    try:
        if not raw_month: raise ValueError
        year, month = map(int, raw_month.split("-"))
        start = date(year, month, 1)
    except (TypeError, ValueError):
        start = date.today().replace(day=1)
        year, month = start.year, start.month
    end = date(year, month, calendar.monthrange(year, month)[1])
    return start, end, start.strftime("%Y-%m")


def _money(value):
    return value if isinstance(value, Decimal) else Decimal(value or 0)


@bp.get("/<string:employee_id>/attendance")
@login_required
def attendance(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    today = date.today()
    filter_mode = request.args.get("range", "month").strip().lower()
    if filter_mode not in {"today", "week", "month", "custom", "all"}: filter_mode = "month"
    month_start, month_end, month = _month_range(request.args.get("month"))
    start, end = month_start, month_end
    if filter_mode == "today":
        start = end = today
    elif filter_mode == "week":
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
    elif filter_mode == "custom":
        try:
            start = date.fromisoformat(request.args.get("start", ""))
            end = date.fromisoformat(request.args.get("end", ""))
        except ValueError:
            flash("Choose both dates for a custom attendance range.", "error")
            start, end = month_start, month_end
            filter_mode = "month"
        if end < start:
            flash("The end date must be on or after the start date.", "error")
            start, end = end, start
    elif filter_mode == "all":
        start = end = None
    project_id = request.args.get("project_id", type=int)
    work_time = request.args.get("work_time", "")
    valid_work_times = {item[0] for item in WORK_TIMES}
    if work_time not in valid_work_times: work_time = ""
    query = Attendance.query.filter(Attendance.labour_id == labour.id)
    if start: query = query.filter(Attendance.attendance_date >= start)
    if end: query = query.filter(Attendance.attendance_date <= end)
    if project_id: query = query.filter(Attendance.project_id == project_id)
    if work_time: query = query.filter(Attendance.work_time == work_time)
    records = query.order_by(Attendance.attendance_date.desc(), Attendance.id.desc()).all()
    total = sum((_money(item.calculated_rate) for item in records), Decimal("0"))
    status_counts = {status: sum(item.work_time == status for item in records) for status in ("Full Day", "Half Day", "Absent")}
    status_counts["Present"] = sum(item.work_time != "Absent" for item in records)
    return render_template("labour/attendance.html", labour=labour, records=records, total=total, month=month, start=start, end=end, status_counts=status_counts, filter_mode=filter_mode, project_id=project_id, work_time=work_time, projects=Project.query.order_by(Project.name).all(), work_times=[item[0] for item in WORK_TIMES], today=today)


def _create_account_expense(labour):
    amount = Decimal(request.form.get("amount", ""))
    payment_date = date.fromisoformat(request.form.get("payment_date", ""))
    payment_type = request.form.get("payment_type", "Advance")
    if amount <= 0 or amount.as_tuple().exponent < -2: raise ValueError
    if payment_type not in ("Advance", "Payment"): raise ValueError
    note = request.form.get("note", "").strip() or None
    category = ExpenseCategory.query.filter_by(code="labour_payment", is_active=True).first()
    if not category: raise ValueError("Labour payment category is unavailable. Run flask seed-categories first.")
    expense = Expense(category_id=category.id, amount=amount, expense_date=payment_date, labour_id=labour.id, subcategory=payment_type, purpose=note, created_by=current_user.id)
    db.session.add(expense)
    db.session.flush()
    db.session.add(LabourPayment(expense_id=expense.id, labour_id=labour.id, payment_date=payment_date, amount=amount, payment_type=payment_type, note=note, created_by=current_user.id))
    db.session.commit()
    return payment_date


@bp.route("/<string:employee_id>/accounts", methods=["GET", "POST"])
@login_required
def accounts(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    if request.method == "POST":
        try:
            payment_date = _create_account_expense(labour)
            flash("Money record added.", "success")
            return redirect(url_for("labour.accounts", employee_id=labour.employee_id, month=payment_date.strftime("%Y-%m")))
        except (ValueError, TypeError):
            db.session.rollback()
            flash("Enter a valid positive amount and date.", "error")
    selected_month = request.args.get("month", date.today().strftime("%Y-%m"))
    start, end, month = _month_range(selected_month)
    from_raw = request.args.get("from", start.isoformat()).strip()
    to_raw = request.args.get("to", end.isoformat()).strip()
    try:
        filter_start = date.fromisoformat(from_raw)
        filter_end = date.fromisoformat(to_raw)
    except ValueError:
        flash("Choose valid account filter dates.", "error")
        filter_start, filter_end = start, end
        from_raw, to_raw = start.isoformat(), end.isoformat()
    if filter_end < filter_start:
        flash("The end date must be on or after the start date.", "error")
        filter_start, filter_end = filter_end, filter_start
        from_raw, to_raw = filter_start.isoformat(), filter_end.isoformat()

    project_id = request.args.get("project_id", type=int)
    activity_type = request.args.get("activity_type", "all").strip().lower()
    if activity_type not in {"all", "attendance", "advance", "payment"}:
        activity_type = "all"
    keyword = request.args.get("q", "").strip()
    min_raw, max_raw = request.args.get("min_amount", "").strip(), request.args.get("max_amount", "").strip()
    try:
        min_amount = Decimal(min_raw) if min_raw else None
        max_amount = Decimal(max_raw) if max_raw else None
        if min_amount is not None and min_amount < 0: raise ValueError
        if max_amount is not None and max_amount < 0: raise ValueError
    except Exception:
        flash("Amount filters must be positive numbers.", "error")
        min_amount = max_amount = None
        min_raw = max_raw = ""

    attendance_query = Attendance.query.filter(Attendance.labour_id == labour.id, Attendance.attendance_date.between(filter_start, filter_end))
    payment_query = LabourPayment.query.filter(LabourPayment.labour_id == labour.id, LabourPayment.payment_date.between(filter_start, filter_end))
    if project_id:
        attendance_query = attendance_query.filter(Attendance.project_id == project_id)
        payment_query = payment_query.filter(LabourPayment.expense.has(Expense.project_id == project_id))
    if keyword:
        attendance_query = attendance_query.filter(Attendance.project.has(Project.name.ilike(f"%{keyword}%")))
        payment_query = payment_query.filter(or_(LabourPayment.note.ilike(f"%{keyword}%"), LabourPayment.expense.has(Expense.purpose.ilike(f"%{keyword}%"))))
    if min_amount is not None:
        attendance_query = attendance_query.filter(Attendance.calculated_rate >= min_amount)
        payment_query = payment_query.filter(LabourPayment.amount >= min_amount)
    if max_amount is not None:
        attendance_query = attendance_query.filter(Attendance.calculated_rate <= max_amount)
        payment_query = payment_query.filter(LabourPayment.amount <= max_amount)
    if activity_type == "advance":
        attendance_records = []
        payments = payment_query.filter(LabourPayment.payment_type == "Advance").order_by(LabourPayment.payment_date.desc(), LabourPayment.id.desc()).all()
    elif activity_type == "payment":
        attendance_records = []
        payments = payment_query.filter(LabourPayment.payment_type == "Payment").order_by(LabourPayment.payment_date.desc(), LabourPayment.id.desc()).all()
    elif activity_type == "attendance":
        attendance_records = attendance_query.order_by(Attendance.attendance_date.desc(), Attendance.id.desc()).all()
        payments = []
    else:
        attendance_records = attendance_query.order_by(Attendance.attendance_date.desc(), Attendance.id.desc()).all()
        payments = payment_query.order_by(LabourPayment.payment_date.desc(), LabourPayment.id.desc()).all()
    earned = sum((_money(item.calculated_rate) for item in attendance_records), Decimal("0"))
    taken = sum((_money(item.amount) for item in payments), Decimal("0"))
    activities = ([{"date": item.attendance_date, "kind": "Attendance", "detail": item.work_time, "project": item.project.name, "amount": item.calculated_rate} for item in attendance_records] +
                  [{"date": item.payment_date, "kind": item.payment_type, "detail": item.note or "Money taken", "project": item.expense.project.name if item.expense and item.expense.project else "No project", "amount": item.amount} for item in payments])
    activities.sort(key=lambda item: item["date"], reverse=True)
    return render_template("labour/accounts.html", labour=labour, attendance_records=attendance_records, payments=payments, activities=activities, earned=earned, taken=taken, balance=earned - taken, month=month, start=filter_start, end=filter_end, today=date.today().isoformat(), projects=Project.query.order_by(Project.name).all(), project_id=project_id, activity_type=activity_type, keyword=keyword, min_amount=min_raw, max_amount=max_raw)


@bp.route("/<string:employee_id>/accounts/new", methods=["GET", "POST"])
@login_required
def new_account_expense(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    if request.method == "POST":
        try:
            payment_date = _create_account_expense(labour)
            flash("Money record added.", "success")
            return redirect(url_for("labour.accounts", employee_id=labour.employee_id, month=payment_date.strftime("%Y-%m")))
        except (ValueError, TypeError):
            db.session.rollback()
            flash("Enter a valid positive amount and date.", "error")
    return render_template("labour/account_entry.html", labour=labour, today=date.today().isoformat())


@bp.get("/<string:employee_id>/accounts/history")
@login_required
def account_history(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    from_raw, to_raw = request.args.get("from", "").strip(), request.args.get("to", "").strip()
    try:
        from_date = date.fromisoformat(from_raw) if from_raw else None
        to_date = date.fromisoformat(to_raw) if to_raw else None
    except ValueError:
        flash("Choose valid history filter dates.", "error")
        from_date = to_date = None
        from_raw = to_raw = ""
    if from_date and to_date and to_date < from_date:
        flash("The end date must be on or after the start date.", "error")
        from_date, to_date = to_date, from_date
        from_raw, to_raw = from_date.isoformat(), to_date.isoformat()
    project_id = request.args.get("project_id", type=int)
    payment_type = request.args.get("payment_type", "all").strip().title()
    if payment_type not in {"All", "Advance", "Payment"}: payment_type = "All"
    keyword = request.args.get("q", "").strip()
    min_raw, max_raw = request.args.get("min_amount", "").strip(), request.args.get("max_amount", "").strip()
    try:
        min_amount = Decimal(min_raw) if min_raw else None
        max_amount = Decimal(max_raw) if max_raw else None
        if min_amount is not None and min_amount < 0: raise ValueError
        if max_amount is not None and max_amount < 0: raise ValueError
    except Exception:
        flash("Amount filters must be positive numbers.", "error")
        min_amount = max_amount = None
        min_raw = max_raw = ""

    query = LabourPayment.query.filter_by(labour_id=labour.id)
    if from_date: query = query.filter(LabourPayment.payment_date >= from_date)
    if to_date: query = query.filter(LabourPayment.payment_date <= to_date)
    if project_id: query = query.filter(LabourPayment.expense.has(Expense.project_id == project_id))
    if payment_type != "All": query = query.filter(LabourPayment.payment_type == payment_type)
    if keyword: query = query.filter(or_(LabourPayment.note.ilike(f"%{keyword}%"), LabourPayment.expense.has(Expense.purpose.ilike(f"%{keyword}%"))))
    if min_amount is not None: query = query.filter(LabourPayment.amount >= min_amount)
    if max_amount is not None: query = query.filter(LabourPayment.amount <= max_amount)
    total = sum((_money(item.amount) for item in query.with_entities(LabourPayment.amount).all()), Decimal("0"))
    page = query.order_by(LabourPayment.payment_date.desc(), LabourPayment.id.desc()).paginate(page=request.args.get("page", 1, type=int), per_page=20, error_out=False)
    return render_template("labour/account_history.html", labour=labour, page=page, total=total, projects=Project.query.order_by(Project.name).all(), from_date=from_raw, to_date=to_raw, project_id=project_id, payment_type=payment_type, keyword=keyword, min_amount=min_raw, max_amount=max_raw)

@bp.route("/<string:employee_id>/edit", methods=["GET", "POST"])
@login_required
def edit(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    if request.method == "POST":
        try:
            upload = request.files.get("photo")
            if upload and upload.filename and upload.mimetype not in ("image/png", "image/jpeg", "image/webp"):
                raise ValueError("Labour image must be PNG, JPG, or WebP.")
            update_labour(labour, request.form)
            _save_labour_photo(labour, upload)
            flash("Labour details updated.", "success")
            return redirect(url_for("labour.detail", employee_id=labour.employee_id))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("labour/form.html", labour=labour, employee_id=labour.employee_id)


@bp.post("/<string:employee_id>/photo")
@login_required
def upload_photo(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    try:
        upload = request.files.get("photo")
        if not upload or not upload.filename:
            raise ValueError("Choose an image file to upload.")
        _save_labour_photo(labour, upload)
        flash("Labour photo updated successfully!", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("labour.detail", employee_id=labour.employee_id))


@bp.post("/<string:employee_id>/delete")
@login_required
def delete(employee_id):
    labour = Labour.query.filter_by(employee_id=employee_id.upper()).first()
    if not labour: abort(404)
    name, emp_id = labour.name, labour.employee_id
    delete_labour(labour)
    flash(f"Labour {name} ({emp_id}) deleted successfully.", "success")
    return redirect(url_for("labour.index"))
