from rest_framework.test import APITestCase
from django.urls import reverse

# Create your tests here.


class UserUrlsTest(APITestCase):

    def test_pytest(self):
        assert 1 == 1
        assert 1 != 2

    def test_user_signin_url(self):
        url = reverse("users:login")
        self.assertEqual(url, "/api/v1/usuarios/login")

    def test_user_signup_url(self):
        url = reverse("users:cadastro")
        self.assertEqual(url, "/api/v1/usuarios/cadastro")

    def test_user_me_url(self):
        url = reverse("users:me")
        self.assertEqual(url, "/api/v1/usuarios/me")
