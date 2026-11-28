import os
import re
from decimal import Decimal
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import Company, CompanyAddress, CompanyBankAccount, CompanyDocumentSettings, CompanyFinancialSettings, CompanyTaxSettings, User
from app.settings.services import formatted_address

bp=Blueprint("settings",__name__,url_prefix="/settings")
COUNTRIES={"IN":("India","INR","₹"),"SA":("Saudi Arabia","SAR","ر.س"),"AE":("United Arab Emirates","AED","د.إ"),"US":("United States","USD","$"),"GB":("United Kingdom","GBP","£")}

def admin_only():
    if current_user.role != "admin": abort(403)


def settings_unlocked():
    """Require a fresh admin-password confirmation before profile changes."""
    return session.get("settings_unlocked_user_id") == current_user.id


def _unlock_target():
    return request.values.get("next") if request.values.get("next") in {"edit", "profile"} else "edit"

@bp.get("")
@login_required
def index():
    company=Company.query.filter_by(is_active=True).first()
    return render_template("settings/index.html",company=company,address_text=formatted_address(company),settings_unlocked=settings_unlocked())


@bp.post("/language")
@login_required
def set_language():
    lang = request.form.get("language", "English").strip()
    if lang not in ("English", "Bengali"):
        lang = "English"
    session["app_language"] = lang
    company = Company.query.filter_by(is_active=True).first()
    if company:
        with db.session.no_autoflush:
            financial = company.financial or CompanyFinancialSettings(company=company)
            financial.language = lang
            db.session.add(financial)
            db.session.commit()
    if lang == "Bengali":
        flash("ভাষা বাংলায় পরিবর্তন করা হয়েছে।", "success")
    else:
        flash("Language updated to English.", "success")
    return redirect(url_for("settings.index"))


@bp.route("/unlock", methods=["GET", "POST"])
@login_required
def unlock():
    target = _unlock_target()
    if target == "edit":
        admin_only()
    if request.method == "POST":
        if current_user.check_password(request.form.get("password", "")):
            session["settings_unlocked_user_id"] = current_user.id
            flash("Settings are unlocked for this signed-in session.", "success")
            return redirect(url_for("settings.profile" if target == "profile" else "settings.edit"))
        flash("Incorrect admin password.", "error")
    return render_template("settings/unlock.html", target=target)

@bp.route("/edit",methods=["GET","POST"])
@login_required
def edit():
    admin_only()
    if not settings_unlocked():
        return redirect(url_for("settings.unlock"))
    company=Company.query.filter_by(is_active=True).first()
    if not company:
        company = Company(name="", is_active=True)
        db.session.add(company)
        db.session.flush()
    if request.method=="POST":
        company.name=" ".join(request.form.get("name","").split())
        if not company.name: flash("Company name is required.","error"); return render_template("settings/edit.html",company=company,countries=COUNTRIES)
        with db.session.no_autoflush:
            for field in ("legal_name","trade_name","business_type","registration_number","description","website"):
                setattr(company,field,request.form.get(field,"").strip() or None)
            address=company.address or CompanyAddress(company=company)
            for field in ("address_line_1","address_line_2","city","district","state","state_code","postal_code","phone","alternate_phone","email","accounts_email","contact_person"):
                setattr(address,field,request.form.get(field,"").strip() or None)
            address.country_code=request.form.get("country_code","IN")
            financial=company.financial or CompanyFinancialSettings(company=company)
            _,currency,symbol=COUNTRIES.get(address.country_code,COUNTRIES["IN"]); financial.currency_code=currency; financial.currency_symbol=symbol
            for field in ("timezone","date_format","time_format","default_payment_method"):
                setattr(financial,field,request.form.get(field,"").strip() or None)
            chosen_lang = request.form.get("language", "").strip()
            if chosen_lang in ("English", "Bengali"):
                financial.language = chosen_lang
                session["app_language"] = chosen_lang
            elif not financial.language:
                financial.language = "English"
            financial.invoice_due_days=max(0,int(request.form.get("invoice_due_days",15) or 15)); financial.financial_year_start_month=int(request.form.get("financial_year_start_month",4)); financial.financial_year_start_day=1
            tax=company.tax or CompanyTaxSettings(company=company); tax.country_code=address.country_code; tax.is_tax_registered=bool(request.form.get("is_tax_registered")); tax.gst_registration_type=request.form.get("gst_registration_type") or None; tax.tax_registration_number=request.form.get("tax_registration_number","").upper() or None; tax.pan=request.form.get("pan","").upper() or None
            if address.country_code=="IN" and tax.tax_registration_number and not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d]",tax.tax_registration_number): flash("GSTIN must have a valid 15-character structure.","error"); return render_template("settings/edit.html",company=company,countries=COUNTRIES)
            tax.default_sales_tax_rate=Decimal(request.form.get("default_sales_tax_rate","0") or 0); tax.default_purchase_tax_rate=Decimal(request.form.get("default_purchase_tax_rate","0") or 0); tax.tax_inclusive=bool(request.form.get("tax_inclusive")); tax.reverse_charge_enabled=bool(request.form.get("reverse_charge_enabled"))
            document=company.documents or CompanyDocumentSettings(company=company)
            for field in ("quotation_prefix","invoice_prefix","bill_prefix","default_terms","invoice_footer","primary_color","secondary_color"):
                setattr(document,field,request.form.get(field,"").strip() or None)
            bank=CompanyBankAccount.query.filter_by(company_id=company.id,is_default=True).first() or CompanyBankAccount(company_id=company.id,is_default=True)
            for field in ("bank_name","account_holder","account_number","ifsc_code","branch_name","account_type","upi_id","swift_code"):
                setattr(bank,field,request.form.get(field,"").strip() or None)
            upload=request.files.get("logo")
            if upload and upload.filename:
                if upload.mimetype not in ("image/png","image/jpeg","image/webp"): flash("Logo must be PNG, JPG, or WebP.","error"); return render_template("settings/edit.html",company=company,countries=COUNTRIES)
                filename="company_"+secure_filename(upload.filename); path=os.path.join(bp.root_path,"..","static","uploads"); os.makedirs(path,exist_ok=True); upload.save(os.path.join(path,filename)); company.logo_path="uploads/"+filename
            db.session.add_all([company,address,financial,tax,document,bank]); db.session.commit(); flash("Company settings saved successfully!","success"); return redirect(url_for("settings.index"))
    return render_template("settings/edit.html",company=company,countries=COUNTRIES)


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if not settings_unlocked():
        return redirect(url_for("settings.unlock", next="profile"))
    if request.method == "POST":
        username = " ".join(request.form.get("username", "").split())
        email = request.form.get("email", "").strip().lower()
        if not username or not email:
            flash("Username and email are required.", "error")
            return render_template("settings/profile.html")
        duplicate = User.query.filter(
            (User.username == username) | (User.email == email), User.id != current_user.id,
        ).first()
        if duplicate:
            flash("That username or email is already in use.", "error")
            return render_template("settings/profile.html")
        new_password = request.form.get("new_password", "")
        if new_password:
            if len(new_password) < 8:
                flash("New password must be at least 8 characters.", "error")
                return render_template("settings/profile.html")
            if new_password != request.form.get("confirm_password", ""):
                flash("New password confirmation does not match.", "error")
                return render_template("settings/profile.html")
            current_user.set_password(new_password)
        upload = request.files.get("avatar")
        if upload and upload.filename:
            if upload.mimetype not in ("image/png", "image/jpeg", "image/webp"):
                flash("Profile photo must be PNG, JPG, or WebP.", "error")
                return render_template("settings/profile.html")
            filename = f"user_{current_user.id}_{secure_filename(upload.filename)}"
            path = os.path.join(bp.root_path, "..", "static", "uploads")
            os.makedirs(path, exist_ok=True)
            upload.save(os.path.join(path, filename))
            current_user.avatar_path = "uploads/" + filename
        current_user.username, current_user.email = username, email
        db.session.commit()
        flash("User profile updated.", "success")
        return redirect(url_for("settings.index"))
    return render_template("settings/profile.html")
