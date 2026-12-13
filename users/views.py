from activities.utils import transfer_activity
from setup.utils import get_guest_id
from users.models import User
from users.serializers import UserSerializer
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import AuthenticationFailed
from users.validators import (
    UserRegisterValidator, UserUpdatePasswordValidator, UserUpdateValidator)
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password, check_password
from rest_framework.exceptions import ValidationError


class APIRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        guest_id = get_guest_id(request)

        data = UserRegisterValidator(data=request.data).validate()

        user = User.objects.create(
            name=data["name"],
            email=data["email"],
            password=make_password(data["password"])
        )

        transfer_activity(guest_id, user)

        access_token = RefreshToken.for_user(user).access_token

        return Response({
            "user": UserSerializer(user).data,
            "access_token": str(access_token)
        }, status=201)


class APILoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        guest_id = get_guest_id(request)

        email = request.data.get("email", "")
        password = request.data.get("password", "")

        if not email or not password:
            raise ValidationError(
                detail="Preencha os campos corretamente para efetuar o login",
                code="invalid")

        user = User.objects.filter(email=email).first()

        if not user or not check_password(password, user.password):
            raise AuthenticationFailed("Credenciais inválidas")

        transfer_activity(guest_id, user)

        access_token = RefreshToken.for_user(user).access_token

        return Response({
            "user": UserSerializer(user).data,
            "access_token": str(access_token)
        })


class APIUserMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        data = UserUpdateValidator(
            data=request.data, user=request.user).validate()
        serializer = UserSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            "user": serializer.data
        })


class APIUserUpdataPasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        data = UserUpdatePasswordValidator(
            request.data, user=request.user).validate()

        request.user.set_password(data["password"])
        request.user.save(update_fields=["password"])

        return Response({
            "message": "Senha atualizada com sucesso!"
        })
