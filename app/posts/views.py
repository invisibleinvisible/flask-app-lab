import os

from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    current_app
)

from werkzeug.utils import secure_filename

from app import db
from sqlalchemy import select
from app.users.models import User
from . import posts_bp
from .models import Post
from .tags import Tag
from .forms import PostForm


# Збереження фотографії
def save_post_image(image):

    filename = secure_filename(image.filename)

    upload_folder = os.path.join(
        current_app.root_path,
        "posts",
        "static",
        "uploads"
    )

    os.makedirs(upload_folder, exist_ok=True)

    image.save(
        os.path.join(upload_folder, filename)
    )

    return f"uploads/{filename}"


# Список усіх постів
@posts_bp.route("/")
def posts_list():

    posts = Post.query.order_by(
        Post.posted.desc()
    ).all()

    return render_template(
        "posts/posts.html",
        posts=posts
    )


# Перегляд одного поста
@posts_bp.route("/<int:post_id>")
def post_detail(post_id):

    post = db.session.get(Post, post_id)

    if post is None:
        abort(404)

    return render_template(
        "posts/detail_post.html",
        post=post
    )


# Створення поста
@posts_bp.route("/add", methods=["GET", "POST"])
def add_post():

    form = PostForm()

    tags = db.session.scalars(
        select(Tag).order_by(Tag.name)
    ).all()

    form.tags.choices = [
        (tag.id, tag.name)
        for tag in tags
    ]

    users = db.session.scalars(
        select(User).order_by(User.username)
    ).all()

    form.author.choices = [
        (user.id, user.username)
        for user in users
    ]

    if form.validate_on_submit():

        post = Post(
            title=form.title.data,
            content=form.content.data,
            category=form.category.data,
            user_id=form.author.data,
            tags=[
                tag for tag in tags
                if tag.id in form.tags.data
            ]
        )

        if form.image.data:
            post.image = save_post_image(
                form.image.data
            )

        db.session.add(post)
        db.session.commit()

        flash("Пост успішно створено!", "success")

        return redirect(
            url_for("posts.posts_list")
        )

    return render_template(
        "posts/add_post.html",
        form=form,
        page_title="Додати пост"
    )


# Редагування поста
@posts_bp.route("/edit/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):

    post = db.session.get(Post, post_id)

    if post is None:
        abort(404)

    form = PostForm(obj=post)

    users = db.session.scalars(
        select(User).order_by(User.username)
    ).all()

    form.author.choices = [
        (user.id, user.username)
        for user in users
    ]

    tags = db.session.scalars(
        select(Tag).order_by(Tag.name)
    ).all()

    form.tags.choices = [
        (tag.id, tag.name)
        for tag in tags
    ]

    if not form.is_submitted():
        form.tags.data = [
            tag.id for tag in post.tags
        ]

    if not form.is_submitted():
        form.author.data = post.user_id

    if form.validate_on_submit():

        post.title = form.title.data
        post.content = form.content.data
        post.category = form.category.data
        post.user_id = form.author.data

        post.tags = [
            db.session.get(Tag, tag_id)
            for tag_id in form.tags.data
        ]

        if form.image.data:
            post.image = save_post_image(
                form.image.data
            )

        db.session.commit()

        flash("Пост успішно оновлено!", "success")

        return redirect(
            url_for(
                "posts.post_detail",
                post_id=post.id
            )
        )

    return render_template(
        "posts/add_post.html",
        form=form,
        page_title="Редагувати пост",
        post=post
    )

# Видалення поста
@posts_bp.route("/delete/<int:post_id>", methods=["POST"])
def delete_post(post_id):

    post = db.session.get(Post, post_id)

    if post is None:
        abort(404)

    db.session.delete(post)
    db.session.commit()

    flash("Пост успішно видалено!", "success")

    return redirect(
        url_for("posts.posts_list")
    )