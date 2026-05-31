import os
import sqlite3
from datetime import datetime
from pathlib import Path

import click
from flask import (
    Flask,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)


SAMPLE_POSTS = [
    (
        "Welcome to your Flask blog",
        "A small blog is a great place to learn how routes, templates, and databases work together.",
        """This project is ready for you to explore.

Start by opening the code in app.py. Each page in the site is connected to a route, and each route decides which template to display. Posts are stored in a small SQLite database, so you can learn the full flow without installing a separate database server.

Try creating a post of your own, editing it, and deleting it. Then make the project yours.""",
    ),
    (
        "Why Flask is a friendly first framework",
        "Flask keeps the important ideas visible while giving you room to grow.",
        """Flask is intentionally lightweight. A basic application can fit into one file, which makes it easier to see what happens when a browser requests a page.

As your application grows, you can split routes into blueprints, add user accounts, accept comments, or render Markdown. The small foundation you see here can grow with your skills.""",
    ),
]


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-key-change-in-production"),
        DATABASE=str(Path(app.instance_path) / "blog.sqlite"),
        SEED_SAMPLE_DATA=True,
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

    @app.template_filter("pretty_date")
    def pretty_date(value):
        try:
            return datetime.fromisoformat(value).strftime("%b %d, %Y")
        except (TypeError, ValueError):
            return value

    @app.route("/")
    def index():
        search_query = request.args.get("q", "").strip()
        database = get_db()

        if search_query:
            search_term = f"%{search_query}%"
            posts = database.execute(
                """
                SELECT id, title, excerpt, created_at, updated_at
                FROM post
                WHERE title LIKE ? OR excerpt LIKE ? OR content LIKE ?
                ORDER BY created_at DESC, id DESC
                """,
                (search_term, search_term, search_term),
            ).fetchall()
        else:
            posts = database.execute(
                """
                SELECT id, title, excerpt, created_at, updated_at
                FROM post
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()

        return render_template("index.html", posts=posts, search_query=search_query)

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/posts/<int:post_id>")
    def post_detail(post_id):
        return render_template("post_detail.html", post=get_post(post_id))

    @app.route("/posts/new", methods=("GET", "POST"))
    def create_post():
        if request.method == "POST":
            title, excerpt, content, error = get_post_form()

            if error is None:
                database = get_db()
                database.execute(
                    "INSERT INTO post (title, excerpt, content) VALUES (?, ?, ?)",
                    (title, excerpt, content),
                )
                database.commit()
                flash("Your post has been published.", "success")
                return redirect(url_for("index"))

            flash(error, "error")

        return render_template("post_form.html", page_title="Write a new post")

    @app.route("/posts/<int:post_id>/edit", methods=("GET", "POST"))
    def edit_post(post_id):
        post = get_post(post_id)

        if request.method == "POST":
            title, excerpt, content, error = get_post_form()

            if error is None:
                database = get_db()
                database.execute(
                    """
                    UPDATE post
                    SET title = ?, excerpt = ?, content = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (title, excerpt, content, post_id),
                )
                database.commit()
                flash("Your changes have been saved.", "success")
                return redirect(url_for("post_detail", post_id=post_id))

            flash(error, "error")

        return render_template("post_form.html", page_title="Edit post", post=post)

    @app.route("/posts/<int:post_id>/delete", methods=("POST",))
    def delete_post(post_id):
        get_post(post_id)
        database = get_db()
        database.execute("DELETE FROM post WHERE id = ?", (post_id,))
        database.commit()
        flash("The post has been deleted.", "success")
        return redirect(url_for("index"))

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    with app.app_context():
        if not Path(app.config["DATABASE"]).exists():
            init_db(seed=app.config["SEED_SAMPLE_DATA"])

    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(error=None):
    database = g.pop("db", None)

    if database is not None:
        database.close()


def init_db(seed=False):
    database = get_db()

    with current_app.open_resource("schema.sql") as schema_file:
        database.executescript(schema_file.read().decode("utf-8"))

    if seed:
        database.executemany(
            "INSERT INTO post (title, excerpt, content) VALUES (?, ?, ?)",
            SAMPLE_POSTS,
        )

    database.commit()


@click.command("init-db")
@click.option(
    "--with-sample-data",
    is_flag=True,
    help="Add two example posts after resetting the database.",
)
def init_db_command(with_sample_data):
    """Clear existing data and create new database tables."""
    init_db(seed=with_sample_data)
    click.echo("Initialized the database.")


def get_post(post_id):
    post = get_db().execute(
        """
        SELECT id, title, excerpt, content, created_at, updated_at
        FROM post
        WHERE id = ?
        """,
        (post_id,),
    ).fetchone()

    if post is None:
        abort(404)

    return post


def get_post_form():
    title = request.form.get("title", "").strip()
    excerpt = request.form.get("excerpt", "").strip()
    content = request.form.get("content", "").strip()

    if not title:
        return title, excerpt, content, "A title is required."

    if not content:
        return title, excerpt, content, "Post content is required."

    if not excerpt:
        excerpt = content[:180].rstrip()
        if len(content) > 180:
            excerpt += "..."

    return title, excerpt, content, None


app = create_app()
