
from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    abort
)

from app import db
from . import posts_bp
from .models import Post
from .forms import PostForm


# Список усіх постів
@posts_bp.route("/")
def posts_list():
    posts = Post.query.order_by(
        Post.created_at.desc()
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

    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            content=form.content.data
        )

        db.session.add(post)
        db.session.commit()

        flash("Пост успішно створено!", "success")

        return redirect(url_for("posts.posts_list"))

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

    if form.validate_on_submit():
        form.populate_obj(post)

        db.session.commit()

        flash("Пост успішно оновлено!", "success")

        return redirect(
            url_for("posts.post_detail", post_id=post.id)
        )

    return render_template(
        "posts/add_post.html",
        form=form,
        page_title="Редагувати пост"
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

    return redirect(url_for("posts.posts_list"))
