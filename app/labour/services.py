from decimal import Decimal, InvalidOperation
from sqlalchemy import text
from app.extensions import db
from app.models import Attendance, Expense, Labour, LabourPayment


def next_employee_id():
    """Use PostgreSQL's sequence for concurrent-safe IDs; SQLite supports tests."""
    if db.engine.dialect.name == "postgresql":
        number = db.session.execute(text("SELECT nextval('labour_employee_id_seq')")).scalar_one()
    else:
        numbers = [int(x.employee_id[2:]) for x in Labour.query.filter(Labour.employee_id.isnot(None)).all() if x.employee_id and x.employee_id[2:].isdigit()]
        number = max(numbers, default=0) + 1
    return f"SC{number:03d}"


def employee_id_preview():
    """Read the next display value without consuming the PostgreSQL sequence."""
    if db.engine.dialect.name == "postgresql":
        number, called = db.session.execute(text("SELECT last_value, is_called FROM labour_employee_id_seq")).one()
        return f"SC{(number + 1 if called else number):03d}"
    numbers = [int(x.employee_id[2:]) for x in Labour.query.filter(Labour.employee_id.isnot(None)).all() if x.employee_id and x.employee_id[2:].isdigit()]
    return f"SC{max(numbers, default=0) + 1:03d}"


def validated_labour_values(data):
    name = " ".join(data.get("name", "").split())
    wages_type = data.get("wages_type", "")
    if not name:
        raise ValueError("Name is required.")
    if wages_type not in ("Daily", "Monthly"):
        raise ValueError("Choose Daily or Monthly wages.")
    try:
        wages = Decimal(data.get("wages", ""))
        if wages <= 0 or wages.as_tuple().exponent < -2:
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise ValueError("Wages must be a positive amount with up to two decimal places.")
    return name, wages_type, wages


def create_labour(data):
    name, wages_type, wages = validated_labour_values(data)
    address = " ".join(data.get("address", "").split()) or None
    labour = Labour(employee_id=next_employee_id(), name=name, wages_type=wages_type, wages=wages, address=address)
    db.session.add(labour)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return labour


def update_labour(labour, data):
    labour.name, labour.wages_type, labour.wages = validated_labour_values(data)
    labour.address = " ".join(data.get("address", "").split()) or None
    db.session.commit()
    return labour


def delete_labour(labour):
    """Delete a labour record and its dependent attendance/payment/expense rows, then sync sequence."""
    Attendance.query.filter_by(labour_id=labour.id).delete(synchronize_session=False)
    LabourPayment.query.filter_by(labour_id=labour.id).delete(synchronize_session=False)
    Expense.query.filter_by(labour_id=labour.id).delete(synchronize_session=False)
    db.session.delete(labour)
    db.session.commit()
    if db.engine.dialect.name == "postgresql":
        numbers = [
            int(x.employee_id[2:])
            for x in Labour.query.filter(Labour.employee_id.isnot(None)).all()
            if x.employee_id and x.employee_id[2:].isdigit()
        ]
        max_num = max(numbers, default=0)
        if max_num == 0:
            db.session.execute(text("ALTER SEQUENCE labour_employee_id_seq RESTART WITH 1"))
        else:
            db.session.execute(text("SELECT setval('labour_employee_id_seq', :n, true)"), {"n": max_num})
        db.session.commit()
