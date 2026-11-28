import calendar
import json
from datetime import date, timedelta
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.models import Attendance, Labour, Project
from app.attendance.services import WORK_TIMES, active_labours, rate_for, save_records

bp = Blueprint("attendance", __name__, url_prefix="/attendance")

@bp.get("")
@login_required
def index():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    try: year, mon = map(int, month.split("-")); first = date(year, mon, 1)
    except ValueError:
        first = date.today().replace(day=1)
        year, mon = first.year, first.month
    days_in_month = calendar.monthrange(year, mon)[1]
    last_day = date(year, mon, days_in_month)
    month_rows = Attendance.query.filter(Attendance.attendance_date.between(first, last_day)).all()
    recorded = {row.attendance_date for row in month_rows}
    day_counts = {}
    for row in month_rows:
        day_counts[row.attendance_date] = day_counts.get(row.attendance_date, 0) + 1
    month_overtime = sum((float(row.overtime_hours or 0) for row in month_rows), 0.0)
    active_team_count = Labour.query.filter(Labour.employee_id.isnot(None), Labour.is_active == True).count()
    previous = (first - timedelta(days=1)).strftime("%Y-%m")
    following = (first.replace(day=28) + timedelta(days=4)).replace(day=1).strftime("%Y-%m")
    return render_template(
        "attendance/calendar.html",
        year=year,
        month=mon,
        month_name=calendar.month_name[mon],
        weeks=calendar.monthcalendar(year, mon),
        recorded=recorded,
        day_counts=day_counts,
        month_entries=len(month_rows),
        month_overtime=month_overtime,
        active_team_count=active_team_count,
        days_in_month=days_in_month,
        previous=previous,
        following=following,
        today=date.today(),
        date=date,
    )

@bp.get("/projects")
@login_required
def projects():
    selected = request.args.get("date", date.today().isoformat())
    try: date.fromisoformat(selected)
    except ValueError: selected = date.today().isoformat()
    return render_template("attendance/projects.html", projects=Project.query.filter_by(is_active=True).order_by(Project.name).all(), selected_date=selected)

@bp.get("/records")
@login_required
def records():
    selected = request.args.get("date", "").strip()
    filter_mode = request.args.get("range", "").strip().lower()
    start_raw = request.args.get("start", "").strip()
    end_raw = request.args.get("end", "").strip()
    labour_id = request.args.get("labour_id", type=int)
    project_id = request.args.get("project_id", type=int)
    today = date.today()
    start_date = end_date = None

    # Keep old calendar links such as /records?date=2026-11-10 useful.
    if selected and not filter_mode:
        filter_mode = "custom"
        start_raw = end_raw = selected

    if filter_mode == "today":
        start_date = end_date = today
    elif filter_mode == "week":
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
    elif filter_mode == "month":
        start_date = today.replace(day=1)
        end_date = date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
    elif filter_mode == "custom":
        try:
            start_date = date.fromisoformat(start_raw) if start_raw else None
            end_date = date.fromisoformat(end_raw) if end_raw else None
        except ValueError:
            flash("Choose valid start and end dates.", "error")
            start_date = end_date = None
        if start_date and end_date and end_date < start_date:
            flash("The end date must be on or after the start date.", "error")
            start_date, end_date = end_date, start_date
    else:
        filter_mode = "all"

    query = Attendance.query
    if start_date:
        query = query.filter(Attendance.attendance_date >= start_date)
    if end_date:
        query = query.filter(Attendance.attendance_date <= end_date)
    if labour_id:
        query = query.filter(Attendance.labour_id == labour_id)
    if project_id:
        query = query.filter(Attendance.project_id == project_id)
    records = query.order_by(Attendance.attendance_date.desc(), Attendance.id.desc()).paginate(
        page=request.args.get("page", 1, type=int), per_page=20, error_out=False
    )
    return render_template(
        "attendance/records.html", records=records, filter_mode=filter_mode,
        start_date=start_date.isoformat() if start_date else start_raw,
        end_date=end_date.isoformat() if end_date else end_raw,
        labour_id=labour_id, project_id=project_id,
        labours=Labour.query.order_by(Labour.name).all(),
        projects=Project.query.order_by(Project.name).all(),
    )

@bp.route("/entry", methods=["GET", "POST"])
@login_required
def entry():
    project = Project.query.filter_by(id=request.values.get("project_id", type=int), is_active=True).first()
    selected = request.values.get("date", date.today().isoformat())
    if not project: flash("Select a project before recording attendance.", "error"); return redirect(url_for("attendance.projects", date=selected))
    try: start = date.fromisoformat(selected)
    except ValueError: start = date.today()
    mode = request.values.get("mode", "single")
    end_raw = request.values.get("end", start.isoformat())
    try: end = date.fromisoformat(end_raw)
    except ValueError: end = start
    if end < start or (end - start).days > 30: end = start
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)] if mode == "range" else [start]
    labours = active_labours()
    existing = Attendance.query.filter(Attendance.project_id == project.id, Attendance.attendance_date.in_(days)).all()
    saved = {f"{x.attendance_date}:{x.labour_id}": {"work_time": x.work_time, "overtime_hours": str(x.overtime_hours or 0)} for x in existing}
    labour_data = [{"id":x.id,"name":x.name,"employee_id":x.employee_id,"wages_type":x.wages_type,"wages":str(x.wages)} for x in labours]
    return render_template("attendance/entry.html", project=project, start=start, end=end, mode=mode, days=days, work_times=[x[0] for x in WORK_TIMES], labour_data=json.dumps(labour_data), saved=json.dumps(saved))

@bp.post("/save")
@login_required
def save():
    try:
        project_id = int(request.form.get("project_id", "")); records = json.loads(request.form.get("records", "{}"))
        if not records: raise ValueError("No attendance records to save.")
        save_records(project_id, records, current_user.id)
        flash("Attendance saved successfully!", "success")
        return redirect(url_for("attendance.index"))
    except (ValueError, json.JSONDecodeError) as exc:
        flash(str(exc), "error")
        return redirect(url_for("attendance.index"))

@bp.get("/summary")
@login_required
def summary():
    day = request.args.get("date", date.today().isoformat()); project_id = request.args.get("project_id", type=int)
    items = Attendance.query.filter_by(attendance_date=date.fromisoformat(day), project_id=project_id).all()
    return {"total":len(items), "present":sum(x.work_time != "Absent" for x in items), "absent":sum(x.work_time == "Absent" for x in items), "cost":str(sum((x.calculated_rate for x in items), 0))}
