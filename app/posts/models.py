from datetime import datetime, timezone

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db
from .tags import post_tags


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

    posted = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    category = db.Column(
        db.Enum(
            "news",
            "publication",
            "tech",
            "other",
            name="post_category"
        ),
        nullable=False,
        default="other"
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    image = db.Column(
        db.String(255),
        nullable=True
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    user: Mapped["User | None"] = relationship(
        back_populates="posts"
    )

    tags = db.relationship(
    "Tag",
    secondary=post_tags,
    back_populates="posts"
    )

    def __repr__(self):
        return f"<Post(title={self.title})>"