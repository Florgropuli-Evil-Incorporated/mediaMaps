#sign up and login code should work

import pymysql
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import UserMixin, current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

auth = Blueprint("auth", __name__)


class User(UserMixin):
    #The logged in user, built from a row of the USER table

    def __init__(self, row):
        self.id = row["userID"]  # flask-login stores this in the session cookie
        self.username = row["username"]
        self.email = row["email"]


def load_user(user_id):
    #Called by flask-login on every request to turn the saved id back into a User
    with get_db().cursor() as cur:
        cur.execute(
            "SELECT userID, username, email FROM USER WHERE userID = %s",
            (user_id,),
        )
        row = cur.fetchone()
    return User(row) if row else None


def safe_next(default):
    target = request.args.get("next", "")
    if target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return default


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("routes.home"))

    username = email = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        # check the form
        error = None
        if not 3 <= len(username) <= 100:
            error = "Username must be 3 to 100 characters."
        elif "@" not in email or len(email) > 100:
            error = "Enter a valid email address."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        elif password != confirm:
            error = "Passwords don't match."

        if error is None:
            db = get_db()
            try:
                with db.cursor() as cur:
                    cur.execute(
                        "INSERT INTO USER (email, username, passwordHash) VALUES (%s, %s, %s)",
                        (email, username, generate_password_hash(password)),
                    )
                    user_id = cur.lastrowid
                db.commit()  # nothing is saved until commit
            except pymysql.err.IntegrityError:
                # UNIQUE on email/username in schema.sql
                db.rollback()
                error = "That username or email is already taken."
            else:
                login_user(User({"userID": user_id, "username": username, "email": email}))
                return redirect(url_for("routes.home"))

        flash(error)

    return render_template("register.html", username=username, email=email)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("routes.home"))

    identifier = ""
    if request.method == "POST":
        identifier = request.form.get("login", "").strip()  # email or username
        password = request.form.get("password", "")

        with get_db().cursor() as cur:
            cur.execute(
                "SELECT userID, username, email, passwordHash FROM USER "
                "WHERE email = %s OR username = %s",
                (identifier.lower(), identifier),
            )
            row = cur.fetchone()

        if row and check_password_hash(row["passwordHash"], password):
            login_user(User(row), remember=bool(request.form.get("remember")))
            return redirect(safe_next(url_for("routes.home")))

        # same message either way so nobody can find out which accounts exist
        flash("Wrong username/email or password.")

    return render_template("login.html", login=identifier)


@auth.route("/logout", methods=["POST"])  # POST so other sites cant log people out
@login_required
def logout():
    logout_user()
    return redirect(url_for("routes.home"))
