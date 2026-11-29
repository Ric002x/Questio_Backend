from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import AccessToken
from users.models import User

# Create your tests here.


class UserLoginViewTests(APITestCase):

    def setUp(self):
        self.data = {
            "email": "test@email.com",
            "password": "Password1234#"
        }

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        self.url = reverse("users:login")

    def test_user_login_view_success(self):
        response = self.client.post(self.url, self.data)
        response_data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn("user", response_data)
        self.assertIn("access_token", response_data)
        self.assertEqual(response_data["user"]["name"], self.user.name)

    def test_user_login_view_invalid_credentials(self):
        data = {
            "email": "test@email.com",
            "password": "wrongpassword"
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, 401)

    def test_user_login_view_access_token(self):
        response = self.client.post(self.url, self.data)
        response_data = response.json()

        token = response_data["access_token"]
        decoded_token = AccessToken(token)

        self.assertEqual(str(decoded_token["user_id"]), str(self.user.pk))

    def test_user_view_login_validation_error(self):
        data = {
            "email": "",
            "password": "some_password"
        }
        response = self.client.post(self.url, data)
        self.assertEqual(
            "Preencha os campos corretamente para efetuar o login",
            response.json()[0],
        )
        self.assertEqual(response.status_code, 400)

        data = {
            "email": "test@email.com",
            "password": ""
        }
        response1 = self.client.post(self.url, data)
        self.assertEqual(
            "Preencha os campos corretamente para efetuar o login",
            response1.json()[0],
        )
        self.assertEqual(response1.status_code, 400)
