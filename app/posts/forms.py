
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import (
    DataRequired,
    Length
)


class PostForm(FlaskForm):

    title = StringField(
        "Заголовок",
        validators=[
            DataRequired(message="Введіть заголовок"),
            Length(
                min=3,
                max=150,
                message="Заголовок повинен містити від 3 до 150 символів"
            )
        ]
    )

    content = TextAreaField(
        "Текст поста",
        validators=[
            DataRequired(message="Введіть текст поста"),
            Length(
                min=10,
                message="Текст повинен містити щонайменше 10 символів"
            )
        ]
    )

    submit = SubmitField("Зберегти пост")
