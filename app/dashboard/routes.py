from flask import Blueprint, render_template
from flask_login import login_required
from app.settings.services import get_active_company

bp = Blueprint("dashboard", __name__)

@bp.get("/")
@login_required
def index(): return render_template("dashboard/index.html", company=get_active_company())
