from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from users.models import User
from users.serializers import UserSerializer


class UserMeViewTests(APITestCase):
    def setUp(self):
        self.data = {
            "email": "test@email.com",
            "name": "Test01",
            "password": "Password1234#",
            "confirm_password": "Password1234#"
        }

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        self.url = reverse("users:me")

        data = {
            "email": "test@email.com",
            "password": "Password1234#",
        }
        login_response = self.client.post(reverse("users:login"), data)
        login_response_data = login_response.json()
        self.access_token = login_response_data["access_token"]

    def test_user_me_view_success(self):
        response = self.client.get(self.url, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn("user", response_data)

    def test_user_me_view_no_authorization_fail(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertNotIn("user", response_data)

    def test_user_serializer_success(self):
        serializer = UserSerializer(instance=self.user)
        data = dict(serializer.to_representation(self.user))

        self.assertEqual(
            set(data.keys()),
            {'id', 'name', 'email', 'last_login'}
        )

        self.assertEqual(data['name'], self.user.name)
        self.assertEqual(data['email'], self.user.email)
        self.assertEqual(data['id'], self.user.pk)

    def test_user_me_view_update_success_and_persists(self):
        old_data = self.data.copy()

        self.data["email"] = "new_test@email.com"
        self.data["name"] = "NewTestName"

        response = self.client.put(self.url, self.data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(old_data["email"], response_data["user"]['email'])
        self.assertNotEqual(old_data["name"], response_data["user"]['name'])

        user = User.objects.get(id=self.user.pk)
        self.assertEqual(user.email, self.data["email"])

    def test_user_me_view_put_not_authenticated(self):
        response = self.client.put(self.url, self.data)
        response_data = response.json()
        error = "As credenciais de autenticação não foram fornecidas"

        self.assertEqual(response.status_code, 401)
        self.assertIn(error, response_data['detail'])

    def test_user_me_view_update_validation_error_required_fields(self):
        self.data["email"] = ""
        self.data["name"] = ""

        response = self.client.put(self.url, self.data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        erro = "Esse campo é obrigatório"

        self.assertEqual(response.status_code, 400)

        self.assertEqual(erro, response_data["email"]["message"])
        self.assertEqual(erro, response_data["name"]["message"])

        self.assertEqual("required", response_data["email"]["code"])
        self.assertEqual("required", response_data["name"]["code"])

    def test_user_me_view_update_invalid_body_error(self):
        self.data["email"] = "test"
        self.data["name"] = "test"

        response = self.client.put(self.url, self.data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        email_error = "Formato de email inválido"
        name_error = "É necessário um mínimo de 5 caracteres"

        self.assertEqual(response.status_code, 400)

        self.assertEqual(email_error, response_data["email"]["message"])
        self.assertEqual("invalid", response_data["email"]["code"])

        self.assertEqual(name_error, response_data["name"]["message"])
        self.assertEqual("invalid", response_data["name"]["code"])

    def test_user_me_view_update_error_email_already_exists(self):
        User.objects.create(
            name="Test 2",
            email="test2@email.com",
            password=make_password("Password1234#")
        )

        self.data["email"] = "test2@email.com"

        response = self.client.put(self.url, self.data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        error = "Este email já está cadastrado."

        self.assertEqual(response.status_code, 400)
        self.assertEqual(error, response_data["email"]["message"])


class UserUpdatePasswordViewTests(APITestCase):

    def setUp(self):
        self.old_password = "Password1234#"

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password(self.old_password)
        )

        self.url = reverse("users:atualizar_senha")

        login_data = {
            "email": self.user.email,
            "password": self.old_password,
        }

        login_response = self.client.post(
            reverse("users:login"),
            login_data
        )

        self.access_token = login_response.json()["access_token"]

        self.data = {
            "old_password": self.old_password,
            "password": "NewPassword123#",
            "confirm_password": "NewPassword123#"
        }

    def put_as_authenticated_user(self, data):
        return self.client.put(self.url, data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })

    def test_update_password_success(self):
        response = self.put_as_authenticated_user(self.data)
        response_data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response_data["message"],
            "Senha atualizada com sucesso!"
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password(self.data["password"])
        )

        self.assertFalse(
            self.user.check_password(self.old_password)
        )

    def test_update_password_without_authentication(self):
        response = self.client.put(self.url, self.data)

        self.assertEqual(response.status_code, 401)

    def test_update_password_without_old_password(self):
        data = self.data.copy()
        data.pop("old_password")

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("old_password", response_data)

    def test_update_password_with_incorrect_old_password(self):
        data = self.data.copy()
        data["old_password"] = "WrongPassword123#"

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("old_password", response_data)

    def test_update_password_without_password(self):
        data = self.data.copy()
        data.pop("password")

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response_data)

    def test_update_password_without_confirm_password(self):
        data = self.data.copy()
        data.pop("confirm_password")

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("confirm_password", response_data)

    def test_update_password_with_different_passwords(self):
        data = self.data.copy()
        data["confirm_password"] = "DifferentPassword123#"

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertNotIn("password", response_data)
        self.assertIn("confirm_password", response_data)

    def test_update_password_with_weak_password(self):
        data = self.data.copy()
        data["password"] = "weak"
        data["confirm_password"] = "weak"

        response = self.put_as_authenticated_user(data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response_data)
