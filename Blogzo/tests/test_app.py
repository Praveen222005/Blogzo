import pytest

from app import create_app, get_db


@pytest.fixture()
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite"),
            "SECRET_KEY": "test",
            "SEED_SAMPLE_DATA": False,
        }
    )


@pytest.fixture()
def client(app):
    return app.test_client()


def publish_post(client, **overrides):
    post = {
        "title": "Learning Flask",
        "excerpt": "A practical first post.",
        "content": "Flask makes the request and response flow easy to understand.",
    }
    post.update(overrides)
    return client.post("/posts/new", data=post, follow_redirects=True)


def test_home_page_starts_empty(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Your journal is ready." in response.data


def test_create_view_edit_and_delete_post(client):
    response = publish_post(client)
    assert b"Your post has been published." in response.data
    assert b"Learning Flask" in response.data

    response = client.get("/posts/1")
    assert response.status_code == 200
    assert b"Flask makes the request" in response.data

    response = client.post(
        "/posts/1/edit",
        data={
            "title": "Learning Flask Step by Step",
            "excerpt": "An updated introduction.",
            "content": "The edited post content.",
        },
        follow_redirects=True,
    )
    assert b"Your changes have been saved." in response.data
    assert b"Learning Flask Step by Step" in response.data

    response = client.post("/posts/1/delete", follow_redirects=True)
    assert b"The post has been deleted." in response.data
    assert b"Your journal is ready." in response.data


def test_create_post_generates_excerpt(client, app):
    publish_post(client, excerpt="", content="A short post without a custom excerpt.")

    with app.app_context():
        post = get_db().execute("SELECT excerpt FROM post WHERE id = 1").fetchone()

    assert post["excerpt"] == "A short post without a custom excerpt."


def test_create_post_requires_title_and_content(client):
    response = client.post(
        "/posts/new",
        data={"title": "", "excerpt": "", "content": ""},
    )

    assert response.status_code == 200
    assert b"A title is required." in response.data


def test_search_filters_posts(client):
    publish_post(client)
    publish_post(
        client,
        title="SQLite Notes",
        excerpt="A note about the database.",
        content="SQLite keeps this project simple.",
    )

    response = client.get("/?q=SQLite")

    assert response.status_code == 200
    assert b"SQLite Notes" in response.data
    assert b"Learning Flask" not in response.data


def test_missing_post_returns_custom_404(client):
    response = client.get("/posts/999")

    assert response.status_code == 404
    assert b"That page could not be found." in response.data
