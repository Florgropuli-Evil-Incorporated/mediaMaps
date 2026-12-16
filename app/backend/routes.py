# --------------------------------------------
# Routes for mediamaps.com
# --------------------------------------------

from flask import Blueprint, current_app, render_template, send_from_directory, flash, jsonify, redirect, request, url_for
from .db import get_db
from flask_login import login_required, current_user
import pymysql
from . import media_api

routes = Blueprint("routes", __name__)


@routes.route("/")
@login_required
def home():
    with get_db().cursor() as cur:
        cur.execute("""
            SELECT p.postID, p.postContent, p.likeCount, p.timestamp,
                   m.name AS mediaName, m.imageUrl, p.rating, u.username
            FROM POSTS p
            JOIN MEDIA m ON m.mediaID = p.mediaID
            JOIN USER u ON u.userID = p.userID
            WHERE p.userID = %s
            ORDER BY p.timestamp DESC
            LIMIT 20
        """, (current_user.id,))
        reviews = cur.fetchall()   # inside the with, while the cursor is still open
        return render_template("home.html", reviews=reviews)


@routes.route("/api/media/search")
@login_required
def media_search():
   q = request.args.get("q", "").strip()
   if len(q) < 2:
        return jsonify([])
   return jsonify(media_api.search(q))

def get_or_create_media(source, external_id):
    #Chache function, returns media by mediaID and if its not found it saves it
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT mediaID FROM MEDIA WHERE source = %s AND externalID = %s",
                    (source, external_id))
        row = cur.fetchone()
    if row:
        return row["mediaID"]  # already saved, no api call needed

    info = media_api.details(source, external_id)
    if not info or not info["name"]:
        return None

    with db.cursor() as cur:
        # if two people save the same item at once, the second just gets the existing id
        cur.execute(
            "INSERT INTO MEDIA (source, externalID, type, name, releaseYear, description, imageUrl) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE mediaID = LAST_INSERT_ID(mediaID)",
            (source, external_id, info["type"], info["name"][:255], info["releaseYear"],
             info["description"], info["imageUrl"]),
        )
        return cur.lastrowid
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
    source = request.form.get("source", "")
    external_id = request.form.get("externalID", "")
    content = request.form.get("content", "").strip()
    rating = request.form.get("rating", type=int)

    # check the form again here, the browser checks can be skipped
    if not content or len(content) > 500 or rating not in (1, 2, 3, 4, 5):
        flash("Pick what it's about, give it a rating, and write your review.")
        return redirect(url_for("routes.home"))

    media_id = get_or_create_media(source, external_id)
    if media_id is None:
        flash("Couldn't find that item, try picking it again.")
        return redirect(url_for("routes.home"))

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO POSTS (userID, postContent, rating, mediaID) VALUES (%s, %s, %s, %s)",
                (current_user.id, content, rating, media_id),
            )
        db.commit()  # saves both the new MEDIA row and the post together
    except pymysql.err.Error:
        db.rollback()
        flash("Something went wrong saving your review.")

    return redirect(url_for("routes.home"))

@routes.route("/map")
def map():
    return render_template("map.html")


@routes.route("/profile")
@login_required #redirect for logged out users
def profile():
    return render_template("profile.html")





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
