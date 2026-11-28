from datetime import datetime, timezone
from app.extensions import db

class Company(db.Model):
    __tablename__ = "companies"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False)
    legal_name = db.Column(db.String(180))
    trade_name = db.Column(db.String(180))
    business_type = db.Column(db.String(40))
    registration_number = db.Column(db.String(100))
    description = db.Column(db.Text)
    website = db.Column(db.String(255))
    logo_path = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    address = db.relationship("CompanyAddress", uselist=False, back_populates="company", cascade="all, delete-orphan")
    tax = db.relationship("CompanyTaxSettings", uselist=False, back_populates="company", cascade="all, delete-orphan")
    financial = db.relationship("CompanyFinancialSettings", uselist=False, back_populates="company", cascade="all, delete-orphan")
    documents = db.relationship("CompanyDocumentSettings", uselist=False, back_populates="company", cascade="all, delete-orphan")
    bank_accounts = db.relationship("CompanyBankAccount", backref="company", cascade="all, delete-orphan")

class CompanyAddress(db.Model):
    __tablename__ = "company_addresses"
    id = db.Column(db.Integer, primary_key=True); company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), unique=True, nullable=False)
    address_line_1 = db.Column(db.String(255)); address_line_2 = db.Column(db.String(255)); city = db.Column(db.String(100)); district = db.Column(db.String(100)); state = db.Column(db.String(100)); state_code = db.Column(db.String(5)); postal_code = db.Column(db.String(20)); country_code = db.Column(db.String(3), default="IN")
    phone = db.Column(db.String(40)); alternate_phone = db.Column(db.String(40)); email = db.Column(db.String(255)); accounts_email = db.Column(db.String(255)); contact_person = db.Column(db.String(120))
    company = db.relationship("Company", back_populates="address")

class CompanyTaxSettings(db.Model):
    __tablename__ = "company_tax_settings"
    id = db.Column(db.Integer, primary_key=True); company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), unique=True, nullable=False)
    country_code = db.Column(db.String(3), default="IN"); is_tax_registered = db.Column(db.Boolean, default=False); tax_registration_number = db.Column(db.String(30)); gst_registration_type = db.Column(db.String(30)); pan = db.Column(db.String(20)); default_sales_tax_rate = db.Column(db.Numeric(6,2), default=0); default_purchase_tax_rate = db.Column(db.Numeric(6,2), default=0); tax_inclusive = db.Column(db.Boolean, default=False); reverse_charge_enabled = db.Column(db.Boolean, default=False)
    company = db.relationship("Company", back_populates="tax")

class CompanyFinancialSettings(db.Model):
    __tablename__ = "company_financial_settings"
    id = db.Column(db.Integer, primary_key=True); company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), unique=True, nullable=False)
    currency_code = db.Column(db.String(3), default="INR"); currency_symbol = db.Column(db.String(10), default="₹"); decimal_precision = db.Column(db.Integer, default=2); financial_year_start_month = db.Column(db.Integer, default=4); financial_year_start_day = db.Column(db.Integer, default=1); default_payment_method = db.Column(db.String(40), default="Cash"); invoice_due_days = db.Column(db.Integer, default=15); timezone = db.Column(db.String(60), default="Asia/Kolkata"); date_format = db.Column(db.String(30), default="DD/MM/YYYY"); time_format = db.Column(db.String(20), default="12-hour"); language = db.Column(db.String(30), default="English")
    company = db.relationship("Company", back_populates="financial")

class CompanyBankAccount(db.Model):
    __tablename__ = "company_bank_accounts"
    id = db.Column(db.Integer, primary_key=True); company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, index=True)
    bank_name = db.Column(db.String(120)); account_holder = db.Column(db.String(120)); account_number = db.Column(db.String(80)); ifsc_code = db.Column(db.String(20)); branch_name = db.Column(db.String(120)); account_type = db.Column(db.String(40)); upi_id = db.Column(db.String(120)); swift_code = db.Column(db.String(20)); is_default = db.Column(db.Boolean, default=True)

class CompanyDocumentSettings(db.Model):
    __tablename__ = "company_document_settings"
    id = db.Column(db.Integer, primary_key=True); company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), unique=True, nullable=False)
    quotation_prefix = db.Column(db.String(20), default="QT"); invoice_prefix = db.Column(db.String(20), default="INV"); bill_prefix = db.Column(db.String(20), default="BILL"); quotation_validity_days = db.Column(db.Integer, default=15); default_terms = db.Column(db.Text); invoice_footer = db.Column(db.Text); primary_color = db.Column(db.String(20), default="#4F46E5"); secondary_color = db.Column(db.String(20), default="#8B5CF6"); signature_path = db.Column(db.String(255)); stamp_path = db.Column(db.String(255))
    company = db.relationship("Company", back_populates="documents")
