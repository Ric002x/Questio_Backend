from django.urls import path
from users import views

app_name = "users"

urlpatterns = [
    path('cadastro', view=views.APIRegisterView.as_view(), name="cadastro"),
    path('login', view=views.APILoginView.as_view(), name="login"),
    path('me', view=views.APIUserMeView.as_view(), name="me"),
    path('atualizar-senha', view=views.APIUserUpdataPasswordView.as_view(),
         name="atualizar_senha")
]
