from sqlalchemy import Table, Column, ForeignKey

from app import db


post_tags = Table(
    "post_tags",
    db.metadata,
    Column(
        "post_id",
        ForeignKey("posts.id"),
        primary_key=True
    ),
    Column(
        "tag_id",
        ForeignKey("tags.id"),
        primary_key=True
    )
)


class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    posts = db.relationship(
        "Post",
        secondary=post_tags,
        back_populates="tags"
    )

    def __repr__(self):
        return f"<Tag(name={self.name})>"