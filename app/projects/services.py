from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo
from sqlalchemy import text
from app.extensions import db
from app.models import Project
from app.settings.services import get_active_company
from app.projects.subdivisions import subdivisions

STATUSES={"not_started":"Not Started","running":"Running","completed":"Completed","cancelled":"Cancel","on_hold":"Hold"}
def company_today():
    company=get_active_company(); tz=company.financial.timezone if company and company.financial else "Asia/Kolkata"
    return date.today() if not tz else __import__('datetime').datetime.now(ZoneInfo(tz)).date()
def overdue_projects():
    today=company_today()
    return Project.query.filter(Project.status=="running",Project.estimated_completion_date.isnot(None),Project.estimated_completion_date < today).order_by(Project.estimated_completion_date).all()
def next_project_number():
    if db.engine.dialect.name=="postgresql": n=db.session.execute(text("SELECT nextval('project_number_seq')")).scalar_one()
    else:
        nums=[int(x.project_number[3:]) for x in Project.query.filter(Project.project_number.isnot(None)).all() if x.project_number and x.project_number[3:].isdigit()]; n=max(nums,default=0)+1
    return f"SCP{n:03d}"
def preview_project_number():
    if db.engine.dialect.name=="postgresql":
        n,called=db.session.execute(text("SELECT last_value,is_called FROM project_number_seq")).one(); return f"SCP{(n+1 if called else n):03d}"
    nums=[int(x.project_number[3:]) for x in Project.query.filter(Project.project_number.isnot(None)).all() if x.project_number and x.project_number[3:].isdigit()]; return f"SCP{max(nums,default=0)+1:03d}"
def values(data,number=None):
    name=" ".join(data.get("name","").split()) or number
    try: days=int(data.get("estimated_days","")); start=date.fromisoformat(data.get("work_start_date",""))
    except ValueError: raise ValueError("Starting date and positive required days are required.")
    if days<1: raise ValueError("Positive required days are required.")
    try: capacity=Decimal(data.get("capacity_kg")) if data.get("capacity_kg") else None
    except InvalidOperation: raise ValueError("Capacity must be a valid number.")
    status=data.get("status","not_started")
    if status not in STATUSES: raise ValueError("Invalid project status.")
    company=get_active_company(); country=company.address.country_code if company and company.address else "IN"
    state_name=" ".join(data.get("state_name","").split()); area=" ".join(data.get("area","").split())
    available=dict(subdivisions(country, company.address.state if company and company.address else None))
    state_code=next((code for code,label in available.items() if label==state_name),None)
    if not state_name or state_code is None: raise ValueError("Choose a valid state for the configured company country.")
    if not area: raise ValueError("Area is required.")
    if len(area)>150: raise ValueError("Area must be 150 characters or fewer.")
    return dict(name=name,location=f"{area}, {state_name}",country_code=country,state_code=state_code,state_name=state_name,area=area,estimated_days=days,work_start_date=start,estimated_completion_date=start+timedelta(days=days-1),capacity_kg=capacity,status=status)
