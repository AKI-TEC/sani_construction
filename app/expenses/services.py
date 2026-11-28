from datetime import date
from decimal import Decimal, InvalidOperation
from app.extensions import db
from app.models import CreditSale, Expense, ExpenseCategory, Labour, LabourPayment, Project

CATEGORY_DEFINITIONS = [
 {"order":1,"name":"Office Tiffin","code":"office_tiffin","fields":[["subcategory","Expense item","select","Tea,Smoke,Panmasala,Others",True]]},
 {"order":2,"name":"Material Purchase","code":"material_purchase","fields":[["supplier_name","Supplier name","text","",True],["product_name","Product name","text","",True]]},
 {"order":3,"name":"Labour Advance","code":"labour_advance","fields":[["labour_id","Labour name","labour","",True],["project_id","Working site / project","project","",False]]},
 {"order":4,"name":"Labour Payment","code":"labour_payment","fields":[["labour_id","Labour name","labour","",True],["payment_type","Record as","select","Payment,Advance",True],["note","Note","text","",False]]},
 {"order":5,"name":"Home Expense","code":"home_expense","fields":[["subcategory","Type","select","Purchase,Cash,Transfer,Others",True]]},
 {"order":6,"name":"Credit Sale","code":"credit_sale","fields":[["customer_name","Customer name","text","",True]]},
 {"order":7,"name":"Business Expense","code":"business_expense","fields":[["subcategory","Expense type","select","Purchase,Labour Payment,Tools Purchase,Others",True]]},
 {"order":8,"name":"Donation","code":"donation","fields":[["recipient_name","To","text","",True]]},
 {"order":9,"name":"Tools / Assets Purchase","code":"asset_purchase","fields":[["product_name","Tool / asset name","text","",True]]},
 {"order":10,"name":"Labour Tiffin and Lunch","code":"labour_tiffin","fields":[["project_id","Project","project","",True]]},
 {"order":11,"name":"Personal Expense","code":"personal_expense","fields":[["purpose","For","text","",True],["payment_type","Type","select","Cash,UPI,Others",True]]},
]
DEFS = {x["code"]: x for x in CATEGORY_DEFINITIONS}

def form_data():
    return CATEGORY_DEFINITIONS, Labour.query.filter_by(is_active=True).order_by(Labour.name).all(), Project.query.filter_by(is_active=True).order_by(Project.name).all()

def save_transaction(data, user_id):
    code = data.get("category", "")
    config = DEFS.get(code)
    if not config: raise ValueError("Choose an expense type.")
    try:
        amount = Decimal(data.get("amount", ""))
        if amount <= 0: raise InvalidOperation
    except (InvalidOperation, ValueError): raise ValueError("Enter an amount greater than zero.")
    try: transaction_date = date.fromisoformat(data.get("transaction_date", ""))
    except ValueError: raise ValueError("Enter a valid date.")
    values = {}
    for key, _, kind, _, required in config["fields"]:
        value = data.get(key, "").strip()
        if required and not value: raise ValueError(f"{key.replace('_', ' ').title()} is required.")
        if kind in ("labour", "project") and value:
            model = Labour if kind == "labour" else Project
            try: obj = db.session.get(model, int(value))
            except ValueError: obj = None
            if not obj or not obj.is_active: raise ValueError(f"Select a valid {key.replace('_id','')}.")
            values[key] = obj.id
        elif key: values[key] = value or None
    if code == "credit_sale":
        tx = CreditSale(customer_name=values["customer_name"], amount=amount, sale_date=transaction_date, created_by=user_id)
    else:
        category = ExpenseCategory.query.filter_by(code=code, is_active=True).first()
        if not category: raise ValueError("Expense category is unavailable. Run flask init-db first.")
        expense_values = dict(values)
        if code == "labour_payment":
            expense_values["purpose"] = expense_values.pop("note", None)
        tx = Expense(category_id=category.id, amount=amount, expense_date=transaction_date, created_by=user_id, **expense_values)
    db.session.add(tx)
    db.session.flush()
    if code in ("labour_advance", "labour_payment"):
        payment_type = "Advance" if code == "labour_advance" else values["payment_type"]
        db.session.add(LabourPayment(expense_id=tx.id, labour_id=values["labour_id"], payment_date=transaction_date, amount=amount, payment_type=payment_type, note=values.get("note") or "Expense entry", created_by=user_id))
    db.session.commit()
    return tx, code == "credit_sale"
