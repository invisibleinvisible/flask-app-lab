
from datetime import datetime, timezone

from app import db


class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(150),
        nullable=False
    )

    content = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
)

    author = db.Column(
        db.String(20),
        default="Anonymous",
        nullable=False
)

    def __repr__(self):
        return f"<Post {self.title}>"
