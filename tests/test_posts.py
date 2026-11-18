
import pytest

from app import create_app, db
from app.posts.models import Post


@pytest.fixture
def app():
    app = create_app("testing")

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_post(app):
    post = Post(
        title="Тестовий пост",
        content="Це текст тестового поста для перевірки."
    )

    db.session.add(post)
    db.session.commit()

    return post


# Перевірка списку постів
def test_posts_list(client):
    response = client.get("/posts/")

    assert response.status_code == 200


# Перевірка створення поста
def test_add_post(client):
    response = client.post(
        "/posts/add",
        data={
            "title": "Новий тестовий пост",
            "content": "Це текст нового тестового поста."
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert "Новий тестовий пост" in response.get_data(as_text=True)


# Перевірка перегляду поста
def test_post_detail(client, sample_post):
    response = client.get(f"/posts/{sample_post.id}")

    assert response.status_code == 200
    assert "Тестовий пост" in response.get_data(as_text=True)


# Перевірка редагування поста
def test_edit_post(client, sample_post):
    response = client.post(
        f"/posts/edit/{sample_post.id}",
        data={
            "title": "Оновлений заголовок",
            "content": "Оновлений текст тестового поста."
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert "Оновлений заголовок" in response.get_data(as_text=True)


# Перевірка видалення поста
def test_delete_post(client, sample_post):
    response = client.post(
        f"/posts/delete/{sample_post.id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with client.application.app_context():
        post = db.session.get(Post, sample_post.id)
        assert post is None


# Перевірка 404 для неіснуючого поста
def test_post_not_found(client):
    response = client.get("/posts/99999")

    assert response.status_code == 404


# Перевірка валідації форми
def test_add_post_invalid_data(client, app):
    response = client.post(
        "/posts/add",
        data={
            "title": "А",
            "content": "Текст"
        }
    )

    assert response.status_code == 200

    with app.app_context():
        assert Post.query.count() == 0