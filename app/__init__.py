from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from dotenv import load_dotenv
from app.config import Config
from app.extensions import db, migrate, login_manager, csrf


def create_app(config_object=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object or Config)
    # Railway terminates HTTPS before forwarding a request to this container.
    # Trust just that first proxy so secure URLs and cookies work correctly.
    if app.config.get("SESSION_COOKIE_SECURE"):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    db.init_app(app); migrate.init_app(app, db); login_manager.init_app(app); csrf.init_app(app)
    from app.models import User, Labour, Project, ExpenseCategory, Expense, CreditSale, Attendance, LabourPayment, Quotation, QuotationItem, SalesOrder, Invoice, Customer, ItemCatalog, Purchase, Company, CompanyAddress, CompanyTaxSettings, CompanyFinancialSettings, CompanyBankAccount, CompanyDocumentSettings  # register models
    from app.auth.routes import bp as auth_bp
    from app.dashboard.routes import bp as dashboard_bp
    from app.expenses.routes import bp as expenses_bp
    from app.labour.routes import bp as labour_bp
    from app.attendance.routes import bp as attendance_bp
    from app.settings.routes import bp as settings_bp
    from app.projects.routes import bp as projects_bp
    from app.sales.routes import bp as sales_bp
    from app.accounting.routes import bp as accounting_bp
    from app.purchases.routes import bp as purchases_bp
    from app.gst.routes import bp as gst_bp
    from app.modules.routes import bp as modules_bp
    app.register_blueprint(auth_bp); app.register_blueprint(dashboard_bp); app.register_blueprint(expenses_bp); app.register_blueprint(labour_bp); app.register_blueprint(attendance_bp); app.register_blueprint(settings_bp); app.register_blueprint(projects_bp); app.register_blueprint(sales_bp); app.register_blueprint(accounting_bp); app.register_blueprint(purchases_bp); app.register_blueprint(gst_bp); app.register_blueprint(modules_bp)
    @app.context_processor
    def overdue_notifications():
        from flask_login import current_user
        if not current_user.is_authenticated: return {"overdue_notification_count":0,"overdue_notification_projects":[]}
        from app.projects.services import overdue_projects
        records=overdue_projects()
        return {"overdue_notification_count":len(records),"overdue_notification_projects":records}
    @app.context_processor
    def inject_company():
        from flask import session
        from app.settings.services import get_active_company
        company = get_active_company()
        db_lang = (company.financial.language if company and company.financial and company.financial.language else "English")
        app_language = session.get("app_language") or db_lang or "English"
        if app_language not in ("English", "Bengali"):
            app_language = "English"
        return {"company": company, "active_company": company, "app_language": app_language}
    @app.get("/health")
    def health():
        return {"status": "ok"}, 200
    register_commands(app)
    return app


def register_commands(app):
    import click
    from app.models import User, Labour, Project, ExpenseCategory, Company, CompanyAddress, CompanyFinancialSettings, CompanyTaxSettings, CompanyDocumentSettings
    from app.extensions import db
    from app.expenses.services import CATEGORY_DEFINITIONS

    @app.cli.command("init-db")
    def init_db():
        """Create tables and seed the fixed expense categories."""
        db.create_all(); seed_categories(); click.echo("Database initialized.")

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(username, email, password):
        if User.query.filter((User.username == username) | (User.email == email)).first():
            raise click.ClickException("That username or email is already in use.")
        user = User(username=username, email=email, role="admin"); user.set_password(password)
        db.session.add(user); db.session.commit(); click.echo("Administrator created.")

    @app.cli.command("set-user-password")
    @click.option("--username", required=True)
    @click.password_option()
    def set_user_password(username, password):
        """Reset an existing user's password without exposing a hash in SQL."""
        user = User.query.filter_by(username=username).first()
        if not user:
            raise click.ClickException("User not found.")
        if len(password) < 8:
            raise click.ClickException("Password must contain at least 8 characters.")
        user.set_password(password)
        db.session.commit()
        click.echo("Password updated.")

    @app.cli.command("seed-reference-data")
    def seed_reference_data():
        seed_categories()
        for model, names in ((Labour, ["Ramesh Kumar", "Arjun Das"]), (Project, ["Riverside Renovation", "Warehouse Fit-out"])):
            for name in names:
                if not model.query.filter_by(name=name).first(): db.session.add(model(name=name))
        db.session.commit(); click.echo("Sample labour and project records seeded.")

    @app.cli.command("seed-labours")
    def seed_labours():
        """Create the Phase 2 demonstration employees without duplicates."""
        from decimal import Decimal
        from app.labour.services import create_labour
        records = [("JS00001", "Sofiullah", "Monthly", Decimal("25000")), ("JS00002", "Imran", "Daily", Decimal("450")), ("JS00003", "Hasibul", "Daily", Decimal("500"))]
        for employee_id, name, wages_type, wages in records:
            if not Labour.query.filter_by(employee_id=employee_id).first():
                db.session.add(Labour(employee_id=employee_id, name=name, wages_type=wages_type, wages=wages))
        # Keep PostgreSQL's sequence ahead of explicitly inserted seed IDs.
        db.session.commit()
        if db.engine.dialect.name == "postgresql":
            from sqlalchemy import text
            db.session.execute(text("SELECT setval('labour_employee_id_seq', GREATEST((SELECT COALESCE(MAX(CAST(SUBSTRING(employee_id FROM 3) AS INTEGER)), 0) FROM labours), 1), true)"))
            db.session.commit()
        click.echo("Labour seed records are ready.")

    @app.cli.command("seed-projects")
    def seed_projects():
        from datetime import date
        samples=[("JSP0001","Project Alpha","Kolkata"),("JSP0002","Project Beta","Howrah"),("JSP0003","Project Gamma","Hooghly"),("JSP0004","Other Work","Kolkata")]
        for number,name,location in samples:
            project=Project.query.filter_by(name=name).first()
            if not project: project=Project(name=name); db.session.add(project)
            project.project_number=project.project_number or number; project.location=project.location or location; project.estimated_days=project.estimated_days or 30; project.work_start_date=project.work_start_date or date.today(); project.estimated_completion_date=project.estimated_completion_date or date.today(); project.status="running"; project.is_active=True
            if not project.state_name: project.country_code="IN"; project.state_code="IN-WB"; project.state_name="West Bengal"
            if not project.area: project.area=location
            project.location=f"{project.area}, {project.state_name}"
        db.session.commit(); click.echo("Attendance projects are ready.")
        if db.engine.dialect.name == "postgresql":
            from sqlalchemy import text
            db.session.execute(text("SELECT setval('project_number_seq', GREATEST((SELECT COALESCE(MAX(CAST(SUBSTRING(project_number FROM 4) AS INTEGER)),0) FROM projects),1), true)")); db.session.commit()

    @app.cli.command("seed-company")
    def seed_company():
        if Company.query.first(): click.echo("Company profile already exists."); return
        company=Company(name="JS Enterprise",legal_name="JS Enterprise",business_type="Proprietorship",website="https://example.com",logo_path="images/js-enterprise-logo.png")
        company.address=CompanyAddress(address_line_1="25 Example Business Road",address_line_2="Sample Commercial Building",city="Kolkata",district="Kolkata",state="West Bengal",state_code="19",postal_code="700001",country_code="IN",phone="+91 90000 00000",email="accounts@example.com")
        company.financial=CompanyFinancialSettings(currency_code="INR",currency_symbol="₹",timezone="Asia/Kolkata",date_format="DD/MM/YYYY",time_format="12-hour",language="English",financial_year_start_month=4,financial_year_start_day=1,default_payment_method="Cash",invoice_due_days=15)
        company.tax=CompanyTaxSettings(country_code="IN",is_tax_registered=True,tax_registration_number="19ABCDE1234F1Z5",pan="ABCDE1234F",gst_registration_type="Regular",default_sales_tax_rate=18,default_purchase_tax_rate=18)
        company.documents=CompanyDocumentSettings(quotation_prefix="QT",invoice_prefix="INV",bill_prefix="BILL",quotation_validity_days=15,primary_color="#4F46E5",secondary_color="#8B5CF6")
        db.session.add(company); db.session.commit(); click.echo("Demo company profile created.")

    @app.cli.command("seed-categories")
    def seed_categories_command():
        """Idempotently create the fixed expense categories after a migration."""
        seed_categories(); click.echo("Expense categories seeded.")

    def seed_categories():
        for item in CATEGORY_DEFINITIONS:
            if not ExpenseCategory.query.filter_by(code=item["code"]).first():
                db.session.add(ExpenseCategory(name=item["name"], code=item["code"], display_order=item["order"]))
        db.session.commit()
