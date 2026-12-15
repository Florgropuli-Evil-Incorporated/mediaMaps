# --------------------------------------------
# Routes for mediamaps.com
# --------------------------------------------

from flask import Blueprint, current_app, render_template, send_from_directory
from .db import get_db
from flask_login import login_required

routes = Blueprint("routes", __name__)


@routes.route("/")
def home():
    With get_db().cursor() as cur:
         cur.execute("""
            SELECT p.postID, p.postContent, p.likeCount, p.timestamp,
                   m.name AS mediaName, m.rating, u.username
            FROM POSTS p
            JOIN MEDIA m ON m.mediaID = p.mediaID
            JOIN USER u ON u.userID = p.userID
            ORDER BY p.timestamp DESC
            LIMIT 20
        """)
        reviews = cur.fetchall()
    return render_template("home.html", reviews=reviews)


@routes.route("/map")
def map():
    return render_template("map.html")


@routes.route("/profile")
@login_required #redirect for logged out users
def profile():
    return render_template("profile.html")


@routes.route("/friends")
def friends():
    return render_template("friends.html")


@routes.route("/settings")
def settings():
    return render_template("settings.html")


@routes.route("/about")
def about():
    return render_template("about.html")


@routes.route("/.well-known/security.txt")
def security_txt():
    return send_from_directory(
        directory=current_app.static_folder,
        path="security.txt",
        mimetype="text/plain; charset=utf-8",
    )

""" This Enables a db test view page
@routes.route("/dbtest")
def dbtest():
    with get_db().cursor() as cur:
        cur.execute("SHOW TABLES")
        return {"tables": [list(row.values())[0] for row in cur.fetchall()]}
"""
