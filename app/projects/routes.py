from datetime import date, timedelta
from decimal import Decimal
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import login_required
from app.extensions import db
from app.models import Attendance, Expense, ExpenseCategory, Labour, LabourPayment, Project
from app.projects.services import STATUSES, company_today, next_project_number, overdue_projects, preview_project_number, values
from app.projects.subdivisions import subdivisions
from app.settings.services import get_active_company
bp=Blueprint("projects",__name__,url_prefix="/projects")
@bp.get("")
@login_required
def index():
 q=request.args.get("q","").strip(); status=request.args.get("status",""); query=Project.query.filter(Project.project_number.isnot(None))
 if q: query=query.filter((Project.name.ilike(f"%{q}%"))|(Project.project_number.ilike(f"%{q}%")))
 if status in STATUSES: query=query.filter_by(status=status)
 projects=query.order_by(Project.project_number).all(); overdue={x.id for x in overdue_projects()}
 return render_template("projects/index.html",projects=projects,statuses=STATUSES,overdue=overdue)
@bp.post("/<project_number>/status")
@login_required
def update_status(project_number):
 project=Project.query.filter_by(project_number=project_number.upper()).first_or_404(); status=request.form.get("status","")
 if status not in STATUSES:
  flash("Choose a valid project status.","error")
 else:
  project.status=status; db.session.commit(); flash(f"{project.name} is now {STATUSES[status]}.","success")
 return redirect(url_for("projects.index",q=request.form.get("q",""),status=request.form.get("filter_status","")))
@bp.route("/new",methods=["GET","POST"])
@login_required
def new():
 if request.method=="POST":
  try:
   number=next_project_number(); project=Project(project_number=number,**values(request.form,number)); db.session.add(project); db.session.commit(); flash("Project created successfully!","success"); return redirect(url_for("projects.detail",project_number=number))
  except ValueError as e: flash(str(e),"error")
 company=get_active_company(); country=company.address.country_code if company and company.address else "IN"; default_state=company.address.state if company and company.address else ""
 return render_template("projects/form.html",project=None,number=preview_project_number(),statuses=STATUSES,today=company_today().isoformat(),states=subdivisions(country,default_state),default_state=default_state,country=country)
@bp.get("/<project_number>")
@login_required
def detail(project_number):
 project=Project.query.filter_by(project_number=project_number.upper()).first_or_404()
 period=request.args.get("period","all"); employee_id=request.args.get("employee_id",type=int); category_id=request.args.get("category_id",type=int)
 from_raw,to_raw=request.args.get("from","").strip(),request.args.get("to","").strip(); today=company_today()
 try: from_date=date.fromisoformat(from_raw) if from_raw else None; to_date=date.fromisoformat(to_raw) if to_raw else None
 except ValueError: flash("Choose valid filter dates.","error"); from_date=to_date=None
 if period=="today": from_date=to_date=today
 elif period=="week": from_date,to_date=today-timedelta(days=today.weekday()),today
 elif period=="month": from_date,to_date=today.replace(day=1),today
 elif period not in {"all","custom"}: period="all"
 if from_date and to_date and from_date>to_date: flash("The end date must be on or after the start date.","error"); from_date,to_date=to_date,from_date
 expense_query=Expense.query.filter_by(project_id=project.id)
 attendance_query=Attendance.query.filter_by(project_id=project.id)
 if employee_id: expense_query=expense_query.filter(Expense.labour_id==employee_id); attendance_query=attendance_query.filter(Attendance.labour_id==employee_id)
 if category_id: expense_query=expense_query.filter(Expense.category_id==category_id)
 if from_date: expense_query=expense_query.filter(Expense.expense_date>=from_date); attendance_query=attendance_query.filter(Attendance.attendance_date>=from_date)
 if to_date: expense_query=expense_query.filter(Expense.expense_date<=to_date); attendance_query=attendance_query.filter(Attendance.attendance_date<=to_date)
 expenses=expense_query.order_by(Expense.expense_date.desc(),Expense.id.desc()).all(); attendance=attendance_query.order_by(Attendance.attendance_date.desc(),Attendance.id.desc()).all()
 total_expenses=sum((item.amount for item in expenses),Decimal("0")); labour_cost=sum((item.calculated_rate for item in attendance),Decimal("0"))
 payments=LabourPayment.query.join(Expense).filter(Expense.project_id==project.id)
 if employee_id: payments=payments.filter(LabourPayment.labour_id==employee_id)
 if from_date: payments=payments.filter(LabourPayment.payment_date>=from_date)
 if to_date: payments=payments.filter(LabourPayment.payment_date<=to_date)
 paid_amount=sum((item.amount for item in payments.all()),Decimal("0"))
 category_totals={}
 for item in expenses: category_totals[item.category.name]=category_totals.get(item.category.name,Decimal("0"))+item.amount
 labour_totals={}
 for item in attendance:
  labour_totals[item.labour.name]=labour_totals.get(item.labour.name,Decimal("0"))+item.calculated_rate
 return render_template("projects/detail.html",project=project,statuses=STATUSES,overdue=project in overdue_projects(),today=today,period=period,expenses=expenses[:4],attendance=attendance[:4],total_expenses=total_expenses,labour_cost=labour_cost,paid_amount=paid_amount,category_totals=sorted(category_totals.items(),key=lambda item:item[1],reverse=True)[:5],labour_totals=sorted(labour_totals.items(),key=lambda item:item[1],reverse=True)[:5],labours=Labour.query.order_by(Labour.name).all(),categories=ExpenseCategory.query.order_by(ExpenseCategory.display_order).all(),employee_id=employee_id,category_id=category_id,attendance_count=len(attendance),expense_count=len(expenses))
@bp.route("/<project_number>/edit",methods=["GET","POST"])
@login_required
def edit(project_number):
 project=Project.query.filter_by(project_number=project_number.upper()).first_or_404()
 if request.method=="POST":
  try: [setattr(project,k,v) for k,v in values(request.form,project.project_number).items()]; db.session.commit(); flash("Project updated successfully!","success"); return redirect(url_for("projects.detail",project_number=project.project_number))
  except ValueError as e: flash(str(e),"error")
 company=get_active_company(); country=company.address.country_code if company and company.address else "IN"
 return render_template("projects/form.html",project=project,number=project.project_number,statuses=STATUSES,today=company_today().isoformat(),states=subdivisions(country,company.address.state if company and company.address else None),default_state=company.address.state if company and company.address else "",country=country)
@bp.get("/api/notifications/overdue-projects")
@login_required
def notifications():
 today=company_today(); records=overdue_projects()
 return jsonify([{"project_number":x.project_number,"name":x.name,"deadline":x.estimated_completion_date.isoformat(),"overdue_days":(today-x.estimated_completion_date).days,"url":url_for("projects.detail",project_number=x.project_number)} for x in records])
