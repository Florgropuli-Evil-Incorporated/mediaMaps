# social tab code
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from .db import get_db

social = Blueprint("social", __name__, url_prefix="/friends")


def query(sql, args=(), one=False):
    """Run a SELECT, return all rows (or just the first)."""
    with get_db().cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchone() if one else cur.fetchall()


def execute(sql, args=()):
    #Run an INSERT/UPDATE/DELETE
    db = get_db()
    with db.cursor() as cur:
        cur.execute(sql, args)
    db.commit()


def is_blocked(a, b):
    #True if either user blocked the other.
    return query(
        "SELECT 1 FROM BLOCKS WHERE (userID = %s AND blockUserID = %s) "
        "OR (userID = %s AND blockUserID = %s)",
        (a, b, b, a), one=True,
    ) is not None


def friendship(a, b):
    """The FRIENDS row between two users in either direction, or None."""
    return query(
        "SELECT userID, friendUserID, accepted FROM FRIENDS "
        "WHERE (userID = %s AND friendUserID = %s) OR (userID = %s AND friendUserID = %s)",
        (a, b, b, a), one=True,
    )


@social.route("")
@login_required
def friends():
    me = current_user.id

    # accepted friends, from either side of the row
    friends = query("""
        SELECT u.userID, u.username FROM FRIENDS f
        JOIN USER u ON u.userID = IF(f.userID = %s, f.friendUserID, f.userID)
        WHERE %s IN (f.userID, f.friendUserID) AND f.accepted = TRUE
        ORDER BY u.username""", (me, me))

    # requests sent to me
    incoming = query("""
        SELECT u.userID, u.username FROM FRIENDS f
        JOIN USER u ON u.userID = f.userID
        WHERE f.friendUserID = %s AND f.accepted = FALSE
        ORDER BY u.username""", (me,))

    # requests I sent that are still waiting
    outgoing = query("""
        SELECT u.userID, u.username FROM FRIENDS f
        JOIN USER u ON u.userID = f.friendUserID
        WHERE f.userID = %s AND f.accepted = FALSE
        ORDER BY u.username""", (me,))

    # username search, skips me, blocked users and people already connected
    q = request.args.get("q", "").strip()
    results = []
    if len(q) >= 2:
        like = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        results = query("""
            SELECT u.userID, u.username FROM USER u
            WHERE u.username LIKE %s AND u.userID <> %s
              AND NOT EXISTS (SELECT 1 FROM BLOCKS b
                              WHERE (b.userID = %s AND b.blockUserID = u.userID)
                                 OR (b.userID = u.userID AND b.blockUserID = %s))
              AND NOT EXISTS (SELECT 1 FROM FRIENDS f
                              WHERE (f.userID = %s AND f.friendUserID = u.userID)
                                 OR (f.userID = u.userID AND f.friendUserID = %s))
            ORDER BY u.username LIMIT 10""", (like, me, me, me, me, me))

    return render_template("friends.html", friends=friends, incoming=incoming,
                           outgoing=outgoing, results=results, q=q)


@social.route("/request/<int:user_id>", methods=["POST"])
@login_required
def send_request(user_id):
    me = current_user.id
    exists = query("SELECT 1 FROM USER WHERE userID = %s", (user_id,), one=True)

    # same message for every case so blocked users cant tell theyre blocked
    if user_id == me or not exists or is_blocked(me, user_id):
        flash("You can't add that user.")
        return redirect(url_for("social.friends"))

    row = friendship(me, user_id)
    if row is None:
        execute("INSERT INTO FRIENDS (userID, friendUserID) VALUES (%s, %s)", (me, user_id))
        flash("Friend request sent.")
    elif not row["accepted"] and row["userID"] == user_id:
        # they already asked me, so adding them accepts it
        execute("UPDATE FRIENDS SET accepted = TRUE WHERE userID = %s AND friendUserID = %s",
                (user_id, me))
        flash("You're now friends.")

    return redirect(url_for("social.friends"))


@social.route("/accept/<int:user_id>", methods=["POST"])
@login_required
def accept(user_id):
    # only requests sent TO me can be accepted by me
    execute("UPDATE FRIENDS SET accepted = TRUE "
            "WHERE userID = %s AND friendUserID = %s AND accepted = FALSE",
            (user_id, current_user.id))
    return redirect(url_for("social.friends"))


@social.route("/remove/<int:user_id>", methods=["POST"])
@login_required
def remove(user_id):
    # used for decline, cancel and unfriend, it deletes the row either way
    me = current_user.id
    execute("DELETE FROM FRIENDS WHERE (userID = %s AND friendUserID = %s) "
            "OR (userID = %s AND friendUserID = %s)", (me, user_id, user_id, me))
    return redirect(url_for("social.friends"))


@social.route("/block/<int:user_id>", methods=["POST"])
@login_required
def block(user_id):
    me = current_user.id
    if user_id != me:
        execute("INSERT IGNORE INTO BLOCKS (userID, blockUserID) VALUES (%s, %s)", (me, user_id))
        execute("DELETE FROM FRIENDS WHERE (userID = %s AND friendUserID = %s) "
                "OR (userID = %s AND friendUserID = %s)", (me, user_id, user_id, me))
        flash("User blocked.")
    return redirect(url_for("social.friends"))
