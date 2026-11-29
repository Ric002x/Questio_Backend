import re
from users.models import User
from rest_framework.exceptions import ValidationError
from django.contrib.auth.hashers import check_password


class UserValidatorBase:
    def __init__(self, data: dict, user=None):
        self.data = data
        self.errors = {}
        self.user = user

    def set_error(self, field: str, message: str, code="invalid"):
        self.errors.setdefault(field, {
            "message": message,
            "code": code
        })

    def strong_password(self, senha):
        regex = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$')

        if not regex.match(senha):
            self.set_error(
                field="password",
                message="A senha deve contar pelo menos 8 caracteres, ' \
                    'incluindo letras maiúsculas e números"
            )

    def validate_name(self, *args, **kwargs):
        name = self.data.get("name", "")

        if not name:
            self.set_error(
                field="name",
                message="Esse campo é obrigatório",
                code="required"
            )

        if len(name) < 5:
            self.set_error(
                field="name",
                message="É necessário um mínimo de 5 caracteres"
            )

        return name

    def validate_email(self, *args, **kwargs):
        email = self.data.get('email')
        email_regex = r"^[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$"  # noqa: E501

        if not email:
            self.set_error(
                field="email",
                message="Esse campo é obrigatório",
                code="required"
            )
            return

        if not re.match(email_regex, email):
            self.set_error(
                field="email",
                message="Formato de email inválido",
                code="invalid"
            )
            return

        if self.user and User.objects.filter(
                email=email).exclude(pk=self.user.pk).exists():
            self.set_error(
                field='email',
                message='Este email já está cadastrado.',
                code='unique'
            )
            return

        if User.objects.filter(email=email).exists():
            self.set_error(
                field="email",
                message="Este email já está cadastrado",
                code="unique"
            )


class UserRegisterValidator(UserValidatorBase):
    def validate(self):
        self.validate_name()
        self.validate_email()
        self.validate_password()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data

    def validate_passwords_match(self, *args, **kwargs):
        password = self.data.get('password')
        confirm_password = self.data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.set_error(
                field="confirm_password",
                message="As senhas precisam ser iguais"
            )

    def validate_password(self, *args, **kwargs):
        password = self.data.get('password')
        confirm_password = self.data.get('confirm_password')

        if not password:
            self.set_error(
                field="password",
                message="Esse campo é obrigatório",
                code="required"
            )
        else:
            self.strong_password(password)

        if not confirm_password:
            self.set_error(
                field="confirm_password",
                message="Esse campo é obrigatório",
                code="required"
            )
            return

        self.validate_passwords_match()


class UserUpdateValidator(UserValidatorBase):
    def validate(self):
        self.validate_name()
        self.validate_email()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data


class UserUpdatePasswordValidator(UserValidatorBase):
    def validate(self):
        self.validate_password()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data

    def validate_passwords_match(self, *args, **kwargs):
        password = self.data.get('password')
        confirm_password = self.data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.set_error(
                field="confirm_password",
                message="As senhas precisam ser iguais"
            )

    def validate_password(self, *args, **kwargs):
        old_password = self.data.get("old_password")
        password = self.data.get('password')
        confirm_password = self.data.get('confirm_password')

        if not self.user:
            return

        if not old_password:
            self.set_error(
                field="old_password",
                message="Esse campo é obrigatório",
                code="required"
            )

        user = User.objects.get(id=self.user.id)

        if not user or not check_password(old_password, user.password):
            self.set_error(
                field="old_password",
                message="A senha não condiz com a anterior",
                code="invalid"
            )

        if not password:
            self.set_error(
                field="password",
                message="Esse campo é obrigatório",
                code="required"
            )
        else:
            self.strong_password(password)

        if not confirm_password:
            self.set_error(
                field="confirm_password",
                message="Esse campo é obrigatório",
                code="required"
            )
            return

        self.validate_passwords_match()
