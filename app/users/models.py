
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db, bcrypt, login_manager
from flask_login import UserMixin


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    username: Mapped[str] = mapped_column(
        db.String(80),
        nullable=False,
        unique=True
    )

    email: Mapped[str] = mapped_column(
        db.String(120),
        nullable=False,
        unique=True
    )

    password: Mapped[str] = mapped_column(
        db.String(255),
        nullable=False
    )

    posts: Mapped[list["Post"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(
            self.password,
            password
        )

    def __repr__(self):
        return f"<User(username={self.username})>"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))