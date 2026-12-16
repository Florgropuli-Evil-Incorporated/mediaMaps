# --------------------------------------------
# Routes for mediamaps.com
# --------------------------------------------

from flask import Blueprint, current_app, render_template, send_from_directory, flash, jsonify, redirect, request, url_for
from .db import get_db
from flask_login import login_required, current_user
import pymysql

routes = Blueprint("routes", __name__)


@routes.route("/")
def home():
    with get_db().cursor() as cur:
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


@routes.route("/api/media")
@login_required
def api_media():
    # list of media for the dropdown in the new post pop up
    with get_db().cursor() as cur:
        cur.execute("SELECT mediaID, name, releaseYear FROM MEDIA ORDER BY name")
        return jsonify(cur.fetchall())


@routes.route("/posts", methods=["POST"])
@login_required
def create_post():
    content = request.form.get("content", "").strip()
    media_id = request.form.get("mediaID", type=int)

    # check the form again here, the browser checks can be skipped
    if not content or len(content) > 500 or media_id is None:
        flash("Write something and pick what it's about.")
        return redirect(url_for("routes.home"))

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO POSTS (userID, postContent, mediaID) VALUES (%s, %s, %s)",
                (current_user.id, content, media_id),
            )
        db.commit()
    except pymysql.err.IntegrityError:
        # mediaID doesn't exist in MEDIA
        db.rollback()
        flash("That media item doesn't exist.")

    return redirect(url_for("routes.home"))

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
