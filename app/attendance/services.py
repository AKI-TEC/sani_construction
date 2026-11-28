import calendar
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from app.extensions import db
from app.models import Attendance, Labour, Project

WORK_TIMES = [("Absent", "0"), ("Full Day", "1"), ("Half Day", "0.5"), ("Double Day", "2"), ("One and Half Day", "1.5"), ("1 Hour", "0.125"), ("2 Hours", "0.25"), ("3 Hours", "0.375"), ("5 Hours", "0.625"), ("6 Hours", "0.75"), ("7 Hours", "0.875")]
MULTIPLIERS = {name: Decimal(value) for name, value in WORK_TIMES}
MONEY = Decimal("0.01")

def rate_for(labour, day, work_time, overtime_hours=0):
    multiplier = MULTIPLIERS[work_time]
    wage = Decimal(labour.wages or 0)
    daily = wage if labour.wages_type == "Daily" else wage / Decimal(calendar.monthrange(day.year, day.month)[1])
    overtime = Decimal(str(overtime_hours or 0))
    return (daily * multiplier + (daily / Decimal("8")) * overtime).quantize(MONEY, rounding=ROUND_HALF_UP)

def active_labours():
    return Labour.query.filter(Labour.is_active.is_(True), Labour.employee_id.isnot(None), Labour.wages.isnot(None)).order_by(Labour.employee_id).all()

def save_records(project_id, records, created_by):
    project = db.session.get(Project, project_id)
    if not project or not project.is_active: raise ValueError("Choose an active project.")
    saved = 0
    labours = {x.id: x for x in active_labours()}
    for raw_day, values in records.items():
        try: day = date.fromisoformat(raw_day)
        except (TypeError, ValueError): raise ValueError("One or more attendance dates are invalid.")
        for raw_labour_id, record in values.items():
            try: labour = labours[int(raw_labour_id)]
            except (KeyError, ValueError): raise ValueError("One or more labour records are invalid.")
            work_time = record.get("work_time", "Absent") if isinstance(record, dict) else record
            overtime_hours = record.get("overtime_hours", 0) if isinstance(record, dict) else 0
            if work_time not in MULTIPLIERS: raise ValueError("Invalid work time.")
            try: overtime_hours = Decimal(str(overtime_hours))
            except Exception: raise ValueError("Overtime must be between 0 and 4 hours.")
            if overtime_hours not in {Decimal("0"), Decimal("1"), Decimal("2"), Decimal("3"), Decimal("4")}:
                raise ValueError("Overtime must be between 0 and 4 whole hours.")
            attendance = Attendance.query.filter_by(labour_id=labour.id, project_id=project.id, attendance_date=day).first()
            if not attendance:
                attendance = Attendance(labour_id=labour.id, project_id=project.id, attendance_date=day, created_by=created_by)
                db.session.add(attendance)
            attendance.work_time = work_time
            attendance.work_multiplier = MULTIPLIERS[work_time]
            attendance.overtime_hours = overtime_hours
            attendance.wage_type_snapshot = labour.wages_type
            attendance.wage_amount_snapshot = labour.wages
            attendance.calculated_rate = rate_for(labour, day, work_time, overtime_hours)
            saved += 1
    db.session.commit()
    return saved
