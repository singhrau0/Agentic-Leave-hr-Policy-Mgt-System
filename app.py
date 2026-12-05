
import os

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify
)

from flask_login import (
    login_required,
    current_user
)

from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

from database import init_db

from auth import (
    init_auth,
    login_employee,
    logout_employee,
    get_user_context,
    role_required
)


load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

CSRFProtect(app)

init_db()
init_auth(app)


# ==========================================
# LOGIN PAGE
# ==========================================

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    error = None

    if request.method == "POST":

        email = request.form.get("email", "")
        password = request.form.get("password", "")

        result = login_employee(email, password)

        if result["success"]:

            return redirect(url_for("dashboard"))

        error = result["message"]

    return render_template(
        "login.html",
        error=error
    )


# ==========================================
# ROLE-BASED DASHBOARD
# ==========================================

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        user=get_user_context()
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_employee()

    return redirect(url_for("login"))


# ==========================================
# CURRENT USER API
# ==========================================

@app.route("/api/me")
@login_required
def get_profile():

    return jsonify(get_user_context())


# ==========================================
# ROLE-BASED TEST APIs
# ==========================================

@app.route("/api/manager")
@role_required("manager")
def manager_api():

    return jsonify({
        "success": True,
        "message": "Manager access granted"
    })


@app.route("/api/hr")
@role_required("hr")
def hr_api():

    return jsonify({
        "success": True,
        "message": "HR access granted"
    })


@app.route("/api/admin")
@role_required("admin")
def admin_api():

    return jsonify({
        "success": True,
        "message": "Admin access granted"
    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
