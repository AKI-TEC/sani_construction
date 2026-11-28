from flask import Blueprint, redirect, render_template, url_for
from flask_login import login_required

bp = Blueprint("modules", __name__, url_prefix="/modules")

@bp.get("/<string:module>")
@login_required
def placeholder(module):
    if module == "projects":
        return redirect(url_for("projects.index"))
    if module == "sales":
        return redirect(url_for("sales.index"))
    if module == "accounting":
        return redirect(url_for("accounting.index"))
    names = {"labour":"Labour", "sales":"Sales", "projects":"Projects", "accounting":"Accounting", "attendance":"Attendance", "settings":"Settings"}
    return render_template("placeholders/module.html", module=names.get(module, "Module"))
