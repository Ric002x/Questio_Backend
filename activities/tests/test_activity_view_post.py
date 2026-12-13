from activities.models import Activity
from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from users.models import User


class APIActivityCreateTest(APITestCase):
    def setUp(self):
        self.url = reverse("activities:create")
        self.data = {
            "prompt": "Atividade com 2 questões sobre o Aquecimento Global"
        }

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        self.access_token = RefreshToken.for_user(self.user).access_token

    def test_activity_create_success(self):
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, 201)

    def test_activity_create_validation_errors(self):
        self.data["prompt"] = ""

        response = self.client.post(self.url, self.data)
        response_data = response.json()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response_data["prompt"]["code"], "required")

    def test_activity_create_save_activity_when_authenticated(self):
        self.client.post(self.url, self.data, headers={
            "Authorization": f"Bearer {self.access_token}"
        })

        activities_count = Activity.objects.count()

        self.assertEqual(activities_count, 1)


class APIActivityGetTest(APITestCase):
    def setUp(self):
        self.url = reverse("activities:read-update")

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        self.access_token = RefreshToken.for_user(self.user).access_token

        Activity.objects.create(
            content={"title": "Testando"},
            user=self.user
        )
        Activity.objects.create(
            content={"title": "Testando2"},
            user=self.user
        )

    def test_get_activities_list(self):
        response = self.client.get(self.url, headers={
            "Authorization": f"Bearer {self.access_token}"
        })
        response_data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Testando", response_data["activities"][1]["content"]["title"])
        self.assertIn(
            "Testando2", response_data["activities"][0]["content"]["title"])

    def test_get_activities_authentication_failed(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 401)


class APIActivityDocCreateTest(APITestCase):
    def setUp(self):
        self.activity = {
            'activity': {
                'title': 'Atividade sobre Aquecimento Global',
                "subject": "Ciências",
                "school_grade": {
                    "grade": 8,
                    "level": "F"
                },
                'questions': [
                    {
                        'question_id': 1,
                        'type': 'objetiva',
                        'question': 'Qual é a principal causa apontada pela comunidade científica para o aquecimento global nas últimas décadas?',  # noqa: 501
                        'options': [
                            {'key': 1, 'text': 'Aumento de gases de efeito estufa na atmosfera devido a atividades humanas.'},  # noqa: 501
                            {'key': 2, 'text': 'Resfriamento natural do planeta causado pelo aumento de áreas verdes.'},  # noqa: 501
                            {'key': 3, 'text': 'Redução da radiação solar que chega diretamente à superfície da Terra.'},  # noqa: 501
                            {'key': 4, 'text': 'Diminuição expressiva na emissão de dióxido de carbono pelas indústrias.'}  # noqa: 501
                        ],
                        'answer': 1},  # noqa: 501
                    {
                        'question_id': 2,
                        'type': 'subjetiva',
                        'question': 'Explique duas consequências ambientais decorrentes do aquecimento global para o planeta.',  # noqa: 501
                        'lines': 5,
                        'answer': 'Espera-se que o aluno cite consequências como o derretimento das geleiras e calotas polares, a elevação do nível médio dos oceanos, a intensificação de eventos climáticos extremos (como secas prolongadas, tempestades e ondas de calor) e ameaças à biodiversidade e aos ecossistemas terrestres e marinhos.'  # noqa: 501
                    }
                ]
            }
        }

        self.url = reverse("activities:doc")

    def test_activity_doc_create_success(self):
        response = self.client.post(self.url, self.activity, format="json")

        self.assertEqual(response.status_code, 200)


class APIActivityUpdateTest(APITestCase):
    def setUp(self) -> None:
        self.url = reverse("activities:read-update")

        self.user = User.objects.create(
            name="Test",
            email="test@email.com",
            password=make_password("Password1234#")
        )

        self.access_token = RefreshToken.for_user(self.user).access_token

        self.data = {
            'id': 1,
            'activity': {
                'title': 'Atividade sobre Aquecimento Global',
                'questions': [
                    {
                        'question_id': 1,
                        'tipo': 'objetiva',
                        'question': 'Qual é a principal causa apontada pela comunidade científica para o aquecimento global nas últimas décadas?',  # noqa: 501
                        'options': [
                            {'key': 1, 'text': 'Aumento de gases de efeito estufa na atmosfera devido a atividades humanas.'},  # noqa: 501
                            {'key': 2, 'text': 'Resfriamento natural do planeta causado pelo aumento de áreas verdes.'},  # noqa: 501
                            {'key': 3, 'text': 'Redução da radiação solar que chega diretamente à superfície da Terra.'},  # noqa: 501
                            {'key': 4, 'text': 'Diminuição expressiva na emissão de dióxido de carbono pelas indústrias.'}  # noqa: 501
                        ],
                        'answer': 'Aumento de gases de efeito estufa na atmosfera devido a atividades humanas.'},  # noqa: 501
                    {
                        'question_id': 2,
                        'tipo': 'subjetiva',
                        'question': 'Explique duas consequências ambientais decorrentes do aquecimento global para o planeta.',  # noqa: 501
                        'lines': 5,
                        'answer': 'Espera-se que o aluno cite consequências como o derretimento das geleiras e calotas polares, a elevação do nível médio dos oceanos, a intensificação de eventos climáticos extremos (como secas prolongadas, tempestades e ondas de calor) e ameaças à biodiversidade e aos ecossistemas terrestres e marinhos.'  # noqa: 501
                    }
                ]
            }
        }

        self.activity_obj = Activity.objects.create(
            content=self.data["activity"],
            user=self.user
        )

    def test_activity_update_authorization_error(self):
        response = self.client.put(self.url)

        self.assertEqual(response.status_code, 401)

    def test_activity_update_success(self):
        self.data["activity"]["title"] = "Teste Mudança Atividade"

        response = self.client.put(
            self.url, self.data, format="json", headers={
                "Authorization": f"Bearer {self.access_token}"
            })

        self.assertEqual(response.status_code, 200)

        self.activity_obj.refresh_from_db()

        self.assertEqual(
            self.activity_obj.content["title"],
            "Teste Mudança Atividade")

    def test_activity_update_not_found(self):
        self.data["id"] = 10

        response = self.client.put(
            self.url, self.data, format="json", headers={
                "Authorization": f"Bearer {self.access_token}"
            })

        self.assertEqual(response.status_code, 404)
