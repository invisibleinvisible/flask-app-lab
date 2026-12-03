
import unittest
from unittest.mock import patch

from app import create_app, db
from app.users.models import User


class FlaskAppTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app("testing")
        self.app.config["TESTING"] = True
        self.app.config["SECRET_KEY"] = "test-secret-key"

        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def create_user(self):
        with self.app.app_context():
            user = User(
                username="student",
                email="student@example.com"
            )
            user.set_password("student123")

            db.session.add(user)
            db.session.commit()

    def test_greetings_page(self):
        response = self.client.get("/users/hi/John?age=30")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"JOHN", response.data)
        self.assertIn(b"30", response.data)

    def test_admin_page(self):
        response = self.client.get(
            "/users/admin",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"ADMINISTRATOR", response.data)
        self.assertIn(b"45", response.data)

    def test_register_page(self):
        response = self.client.get("/users/register")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Реєстрація".encode(), response.data)

    def test_login_page(self):
        response = self.client.get("/users/login")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Вхід".encode(), response.data)

    def test_all_users_empty(self):
        self.create_user()

        self.client.post(
            "/users/login",
            data={
                "email": "student@example.com",
                "password": "student123"
            },
            follow_redirects=True
        )

        with patch("app.users.views.db.session.scalars") as mock_scalars:
            mock_scalars.return_value.all.return_value = []

            response = self.client.get("/users/all")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Поки що немає зареєстрованих користувачів.".encode(),
            response.data
        )

    def test_registration_saves_user(self):
        response = self.client.post(
            "/users/register",
            data={
                "username": "newstudent",
                "email": "newstudent@example.com",
                "password": "student123",
                "confirm_password": "student123"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            user = db.session.scalar(
                db.select(User).where(
                    User.email == "newstudent@example.com"
                )
            )

            self.assertIsNotNone(user)
            self.assertTrue(user.check_password("student123"))

    def test_login_logout(self):
        self.create_user()

        response = self.client.post(
            "/users/login",
            data={
                "email": "student@example.com",
                "password": "student123"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/users/all")
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/users/logout")
        self.assertEqual(response.status_code, 302)

        response = self.client.get("/users/all")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/users/login", response.location)


if __name__ == "__main__":
    unittest.main()
