
from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    make_response,
)
from flask_login import (
    login_user,
    logout_user,
    current_user,
    login_required,
)
from sqlalchemy import select

from app import db
from app.users.models import User
from app.users.forms import RegistrationForm, LoginForm
from . import user_bp


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name = name.upper()
    age = request.args.get("age", default=None, type=int)

    return render_template(
        "users/hi.html",
        name=name,
        age=age
    )


@user_bp.route("/admin")
def admin():
    return redirect(
        url_for(
            "users.greetings",
            name="administrator",
            age=45
        )
    )


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.profile"))

    form = LoginForm()

    if form.validate_on_submit():
        user = db.session.scalar(
            select(User).where(User.email == form.email.data)
        )

        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Ви успішно увійшли в систему!", "success")
            return redirect(url_for("users.profile"))

        flash("Неправильна електронна пошта або пароль.", "danger")

    return render_template("users/login.html", form=form)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.profile"))

    form = RegistrationForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Реєстрація успішна! Тепер увійдіть у систему.", "success")
        return redirect(url_for("users.login"))

    return render_template("users/register.html", form=form)


@user_bp.route("/account")
@login_required
def account():
    return profile()


@user_bp.route("/all")
@login_required
def all_users():
    users = db.session.scalars(select(User)).all()

    return render_template(
        "users/all_users.html",
        users=users,
        users_count=len(users)
    )

@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    username = current_user.username

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add_cookie":
            key = request.form.get("cookie_key", "").strip()
            value = request.form.get("cookie_value", "")
            max_age_input = request.form.get("cookie_max_age", "").strip()

            if not key or key.lower() == current_app.config["SESSION_COOKIE_NAME"].lower():
                flash("Вкажіть коректний ключ cookie.", "danger")
                return redirect(url_for("users.profile"))

            if any(ord(char) < 33 or ord(char) > 126 or char in '()<>@,;:\\"/[]?={}' for char in key):
                flash("Ключ cookie містить недопустимі символи.", "danger")
                return redirect(url_for("users.profile"))

            max_age = None

            if max_age_input:
                try:
                    max_age = int(max_age_input)
                    if max_age <= 0:
                        raise ValueError
                except ValueError:
                    flash("Термін дії має бути додатним числом секунд.", "danger")
                    return redirect(url_for("users.profile"))

            response = make_response(redirect(url_for("users.profile")))
            response.set_cookie(
                key,
                value,
                max_age=max_age,
                httponly=True,
                samesite="Lax"
            )
            flash(f"Cookie «{key}» буде додано.", "success")
            return response

        elif action == "delete_cookie":
            key = request.form.get("delete_key", "").strip()

            if not key:
                flash("Вкажіть ключ cookie для видалення.", "warning")
                return redirect(url_for("users.profile"))

            if key == current_app.config["SESSION_COOKIE_NAME"]:
                flash("Не можна видаляти cookie сесії з профілю.", "danger")
                return redirect(url_for("users.profile"))

            if key not in request.cookies:
                flash(f"Cookie «{key}» не знайдено.", "warning")
                return redirect(url_for("users.profile"))

            response = make_response(redirect(url_for("users.profile")))
            response.delete_cookie(key, samesite="Lax")
            flash(f"Cookie «{key}» видалено.", "success")
            return response

        elif action == "delete_all_cookies":
            response = make_response(redirect(url_for("users.profile")))
            session_cookie = current_app.config["SESSION_COOKIE_NAME"]

            for key in request.cookies:
                if key != session_cookie:
                    response.delete_cookie(key, samesite="Lax")

            flash("Усі користувацькі cookies видалено.", "success")
            return response

        flash("Невідома операція.", "warning")
        return redirect(url_for("users.profile"))

    return render_template(
        "users/profile.html",
        username=username,
        cookies={
            key: value
            for key, value in request.cookies.items()
            if key != current_app.config["SESSION_COOKIE_NAME"]
        },
        theme=request.cookies.get("theme", "light")
    )


@user_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Ви вийшли із системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/set-theme/<theme_name>")
def set_theme(theme_name):
    if not current_user.is_authenticated:
        flash("Спочатку увійдіть у систему.", "warning")
        return redirect(url_for("users.login"))

    if theme_name not in ("light", "dark"):
        flash("Невідома кольорова схема.", "danger")
        return redirect(url_for("users.profile"))

    response = make_response(redirect(url_for("users.profile")))
    response.set_cookie(
        "theme",
        theme_name,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        samesite="Lax"
    )

    flash("Кольорову схему змінено.", "success")
    return response
