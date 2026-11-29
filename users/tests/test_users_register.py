from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from users.models import User

# Create your tests here.


class UserRegisterViewTests(APITestCase):
    def setUp(self):
        self.data = {
            "email": "test@email.com",
            "name": "Test01",
            "password": "Password1234#",
            "confirm_password": "Password1234#"
        }

        self.url = reverse("users:cadastro")

    def test_user_register_view_success(self):
        response = self.client.post(self.url, self.data)
        response_data = response.json()

        self.assertEqual(response.status_code, 201)
        self.assertIn(self.data["email"], response_data["user"]["email"])
        self.assertIn(self.data["name"], response_data["user"]["name"])

        user = User.objects.get(email=self.data["email"])

        self.assertIsNotNone(user)
        self.assertEqual(user.name, self.data["name"])

    def test_user_register_view_validation_error_required_fields(self):
        self.data["email"] = ""
        self.data["name"] = ""
        self.data["password"] = ""
        self.data["confirm_password"] = ""

        response = self.client.post(self.url, self.data)
        response_data = response.json()

        erro = "Esse campo é obrigatório"

        self.assertEqual(response.status_code, 400)

        self.assertEqual(erro, response_data["email"]["message"])
        self.assertEqual(erro, response_data["name"]["message"])
        self.assertEqual(erro, response_data["password"]["message"])
        self.assertEqual(erro, response_data["confirm_password"]["message"])

        self.assertEqual("required", response_data["email"]["code"])
        self.assertEqual("required", response_data["name"]["code"])
        self.assertEqual("required", response_data["password"]["code"])
        self.assertEqual("required", response_data["confirm_password"]["code"])

    def test_user_register_view_invalid_body_error(self):
        self.data["email"] = "test"
        self.data["name"] = "test"
        self.data["password"] = "password"
        self.data["confirm_password"] = "diferent_password"

        response = self.client.post(self.url, self.data)
        response_data = response.json()

        email_error = "Formato de email inválido"
        name_error = "É necessário um mínimo de 5 caracteres"
        password_error = "A senha deve contar pelo menos 8 caracteres, ' \
                    'incluindo letras maiúsculas e números"
        confirm_password_error = "As senhas precisam ser iguais"

        self.assertEqual(response.status_code, 400)

        self.assertEqual(email_error, response_data["email"]["message"])
        self.assertEqual("invalid", response_data["email"]["code"])

        self.assertEqual(name_error, response_data["name"]["message"])
        self.assertEqual("invalid", response_data["name"]["code"])

        self.assertEqual(password_error, response_data["password"]["message"])
        self.assertEqual("invalid", response_data["password"]["code"])

        self.assertEqual(confirm_password_error,
                         response_data["confirm_password"]["message"])
        self.assertEqual("invalid", response_data["confirm_password"]["code"])

    def test_user_register_view_email_already_exists(self):
        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        response = self.client.post(self.url, self.data)
        response_data = response.json()

        error = "Este email já está cadastrado"

        self.assertEqual(response.status_code, 400)
        self.assertEqual(error, response_data["email"]["message"])
        self.assertEqual('unique', response_data["email"]["code"])

        users_count = User.objects.count()
        self.assertEqual(1, users_count)
