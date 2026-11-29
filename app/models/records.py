from datetime import datetime, timezone
from app.extensions import db


class Labour(db.Model):
    __tablename__ = "labours"
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, index=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    wages_type = db.Column(db.String(20))
    wages = db.Column(db.Numeric(14, 2))
    address = db.Column(db.String(300))
    photo_path = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)
    project_number = db.Column(db.String(20), unique=True, index=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    location = db.Column(db.String(255))
    country_code = db.Column(db.String(3))
    state_code = db.Column(db.String(20))
    state_name = db.Column(db.String(150))
    area = db.Column(db.String(150))
    estimated_days = db.Column(db.Integer)
    work_start_date = db.Column(db.Date)
    estimated_completion_date = db.Column(db.Date, index=True)
    capacity_kg = db.Column(db.Numeric(14, 2))
    status = db.Column(db.String(30), nullable=False, default="not_started", index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    @property
    def formatted_location(self):
        return ", ".join(part for part in (self.area, self.state_name) if part) or self.location or "—"


class Attendance(db.Model):
    __tablename__ = "attendance"
    __table_args__ = (db.UniqueConstraint("labour_id", "project_id", "attendance_date", name="uq_attendance_labour_project_date"),)
    id = db.Column(db.Integer, primary_key=True)
    labour_id = db.Column(db.Integer, db.ForeignKey("labours.id"), nullable=False, index=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    attendance_date = db.Column(db.Date, nullable=False, index=True)
    work_time = db.Column(db.String(30), nullable=False)
    work_multiplier = db.Column(db.Numeric(8, 4), nullable=False)
    overtime_hours = db.Column(db.Numeric(4, 1), nullable=False, default=0)
    wage_type_snapshot = db.Column(db.String(20), nullable=False)
    wage_amount_snapshot = db.Column(db.Numeric(14, 2), nullable=False)
    calculated_rate = db.Column(db.Numeric(14, 2), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    labour = db.relationship("Labour")
    project = db.relationship("Project")
    creator = db.relationship("User")


class LabourPayment(db.Model):
    __tablename__ = "labour_payments"
    id = db.Column(db.Integer, primary_key=True)
    expense_id = db.Column(db.Integer, db.ForeignKey("expenses.id"), unique=True, index=True)
    labour_id = db.Column(db.Integer, db.ForeignKey("labours.id"), nullable=False, index=True)
    payment_date = db.Column(db.Date, nullable=False, index=True)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    payment_type = db.Column(db.String(20), nullable=False, default="Advance")
    note = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    labour = db.relationship("Labour")
    expense = db.relationship("Expense", back_populates="labour_payment")
    creator = db.relationship("User")


class ExpenseCategory(db.Model):
    __tablename__ = "expense_categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    code = db.Column(db.String(60), nullable=False, unique=True, index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    display_order = db.Column(db.Integer, nullable=False, default=0)


class Expense(db.Model):
    __tablename__ = "expenses"
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("expense_categories.id"), nullable=False, index=True)
    subcategory = db.Column(db.String(120))
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    expense_date = db.Column(db.Date, nullable=False, index=True)
    supplier_name = db.Column(db.String(180))
    product_name = db.Column(db.String(180))
    labour_id = db.Column(db.Integer, db.ForeignKey("labours.id"), index=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), index=True)
    recipient_name = db.Column(db.String(180))
    purpose = db.Column(db.String(300))
    payment_type = db.Column(db.String(80))
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    category = db.relationship("ExpenseCategory")
    labour = db.relationship("Labour")
    project = db.relationship("Project")
    labour_payment = db.relationship("LabourPayment", back_populates="expense", uselist=False)
    creator = db.relationship("User")


class CreditSale(db.Model):
    __tablename__ = "credit_sales"
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(180), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    sale_date = db.Column(db.Date, nullable=False, index=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    creator = db.relationship("User")


class Quotation(db.Model):
    __tablename__ = "quotations"
    id = db.Column(db.Integer, primary_key=True)
    quotation_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    customer_name = db.Column(db.String(180), nullable=False)
    customer_email = db.Column(db.String(255))
    customer_phone = db.Column(db.String(50))
    customer_address = db.Column(db.Text)
    customer_gstin = db.Column(db.String(30))
    customer_state = db.Column(db.String(100))
    customer_state_code = db.Column(db.String(5))
    shipping_name = db.Column(db.String(180))
    shipping_address = db.Column(db.Text)
    shipping_gstin = db.Column(db.String(30))
    shipping_state = db.Column(db.String(100))
    shipping_state_code = db.Column(db.String(5))
    buyer_order_number = db.Column(db.String(100))
    buyer_order_date = db.Column(db.Date)
    delivery_note = db.Column(db.String(100))
    delivery_note_date = db.Column(db.Date)
    dispatch_doc_no = db.Column(db.String(100))
    dispatched_through = db.Column(db.String(120))
    destination = db.Column(db.String(180))
    payment_terms = db.Column(db.String(180))
    delivery_terms = db.Column(db.String(180))
    hsn_sac = db.Column(db.String(30))
    quotation_date = db.Column(db.Date, nullable=False, index=True)
    valid_until = db.Column(db.Date)
    status = db.Column(db.String(30), nullable=False, default="draft", index=True)
    subtotal = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_mode = db.Column(db.String(20), nullable=False, default="percentage")
    discount_value = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    net_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    tax_mode = db.Column(db.String(20), nullable=False, default="gst")
    tax_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    cgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    sgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    tax_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    creator = db.relationship("User")
    items = db.relationship("QuotationItem", back_populates="quotation", cascade="all, delete-orphan", order_by="QuotationItem.id")


class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False, unique=True, index=True)
    email = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    billing_address = db.Column(db.Text)
    gstin = db.Column(db.String(30))
    state = db.Column(db.String(100))
    state_code = db.Column(db.String(5))
    shipping_name = db.Column(db.String(180))
    shipping_address = db.Column(db.Text)
    shipping_gstin = db.Column(db.String(30))
    shipping_state = db.Column(db.String(100))
    shipping_state_code = db.Column(db.String(5))
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)


class ItemCatalog(db.Model):
    __tablename__ = "item_catalog"
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(300), nullable=False, unique=True, index=True)
    hsn_sac = db.Column(db.String(30))
    unit = db.Column(db.String(20), nullable=False, default="PCS")
    unit_price = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)


class QuotationItem(db.Model):
    __tablename__ = "quotation_items"
    id = db.Column(db.Integer, primary_key=True)
    quotation_id = db.Column(db.Integer, db.ForeignKey("quotations.id", ondelete="CASCADE"), nullable=False, index=True)
    description = db.Column(db.String(300), nullable=False)
    hsn_sac = db.Column(db.String(30))
    unit = db.Column(db.String(20), nullable=False, default="PCS")
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    unit_price = db.Column(db.Numeric(14, 2), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    quotation = db.relationship("Quotation", back_populates="items")


class SalesOrder(db.Model):
    __tablename__ = "sales_orders"
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    quotation_id = db.Column(db.Integer, db.ForeignKey("quotations.id"), nullable=False, unique=True)
    customer_name = db.Column(db.String(180), nullable=False)
    order_date = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(30), nullable=False, default="confirmed", index=True)
    subtotal = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_mode = db.Column(db.String(20), nullable=False, default="percentage")
    discount_value = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    net_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    tax_mode = db.Column(db.String(20), nullable=False, default="gst")
    tax_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    cgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    sgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    tax_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    quotation = db.relationship("Quotation", backref=db.backref("sales_order", uselist=False))
    creator = db.relationship("User")


class Invoice(db.Model):
    __tablename__ = "invoices"
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    quotation_id = db.Column(db.Integer, db.ForeignKey("quotations.id"), nullable=False, unique=True)
    sales_order_id = db.Column(db.Integer, db.ForeignKey("sales_orders.id"), unique=True)
    customer_name = db.Column(db.String(180), nullable=False)
    invoice_date = db.Column(db.Date, nullable=False, index=True)
    due_date = db.Column(db.Date)
    status = db.Column(db.String(30), nullable=False, default="issued", index=True)
    subtotal = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_mode = db.Column(db.String(20), nullable=False, default="percentage")
    discount_value = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    discount_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    net_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    tax_mode = db.Column(db.String(20), nullable=False, default="gst")
    tax_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    cgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    sgst_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    tax_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    quotation = db.relationship("Quotation", backref=db.backref("invoice", uselist=False))
    sales_order = db.relationship("SalesOrder", backref=db.backref("invoice", uselist=False))
    creator = db.relationship("User")


class Purchase(db.Model):
    __tablename__ = "purchases"
    id = db.Column(db.Integer, primary_key=True)
    purchase_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    supplier_name = db.Column(db.String(180), nullable=False, index=True)
    supplier_gstin = db.Column(db.String(30))
    supplier_state_code = db.Column(db.String(5))
    supplier_invoice_number = db.Column(db.String(80))
    purchase_date = db.Column(db.Date, nullable=False, index=True)
    tax_mode = db.Column(db.String(20), nullable=False, default="gst")
    taxable_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    tax_rate = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    tax_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    creator = db.relationship("User")
