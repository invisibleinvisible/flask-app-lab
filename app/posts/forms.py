from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    SubmitField,
    FileField
)

from wtforms.validators import DataRequired, Length

from flask_wtf.file import FileAllowed, FileSize


class PostForm(FlaskForm):

    title = StringField(
        "Заголовок",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    content = TextAreaField(
        "Текст публікації",
        validators=[
            DataRequired()
        ]
    )

    category = SelectField(
        "Категорія",
        choices=[
            ("news", "Новини"),
            ("publication", "Публікація"),
            ("tech", "Технології"),
            ("other", "Інше")
        ],
        validators=[
            DataRequired()
        ]
    )

    author = StringField(
        "Ім'я автора",
        validators=[
            DataRequired(),
            Length(max=20)
        ]
    )

    image = FileField(
        "Зображення поста",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png"],
                "Дозволені лише JPG, JPEG та PNG."
            ),
            FileSize(max_size=2 * 1024 * 1024)
        ]
    )

    submit = SubmitField("Зберегти")