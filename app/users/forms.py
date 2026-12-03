from app.users.models import User
from wtforms.validators import ValidationError
from sqlalchemy import select
from app import db


from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import (
    DataRequired,
    Length,
    Email,
    EqualTo
)


class RegistrationForm(FlaskForm):
    username = StringField(
        "Ім'я користувача",
        validators=[
            DataRequired(),
            Length(min=4, max=16)
        ]
    )

    email = StringField(
        "Електронна пошта",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    confirm_password = PasswordField(
        "Підтвердіть пароль",
        validators=[
            DataRequired(),
            EqualTo("password", message="Паролі повинні збігатися.")
        ]
    )

    submit = SubmitField("Зареєструватися")

    def validate_username(self, username):
        user = db.session.scalar(
            select(User).where(User.username == username.data)
        )
        if user:
            raise ValidationError("Це ім'я користувача вже зайняте.")

    def validate_email(self, email):
        user = db.session.scalar(
            select(User).where(User.email == email.data)
        )
        if user:
            raise ValidationError("Ця електронна пошта вже зареєстрована.")



class LoginForm(FlaskForm):
    email = StringField(
        "Електронна пошта",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField("Увійти")
