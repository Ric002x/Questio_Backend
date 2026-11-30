from pathlib import Path
from django.http import HttpResponse, JsonResponse
from activities.agent.agent_activity import ia_activity_generate
from activities.models import Activity
from activities.serializers import ActivitySerializer
from activities.validators import ActivityJSONValidator
from activities.validators import AtivicityCreateValidator
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.utils import timezone
from activities.validators import ActivityUpdateValidator
from docxtpl import DocxTemplate
from rest_framework.exceptions import ValidationError, AuthenticationFailed
from io import BytesIO
from rest_framework_simplejwt.authentication import JWTAuthentication
from asgiref.sync import sync_to_async

BASE_DIR = Path(__file__).parent


def get_optional_user(request):
    jwt_auth = JWTAuthentication()

    authentication = jwt_auth.authenticate(request)

    if authentication is not None:
        user, token = authentication
        return user

    return request.user


async def activities_create(request):
    try:
        user = await sync_to_async(get_optional_user)(request)
    except AuthenticationFailed as err:
        return JsonResponse({
            "detail": str(err.detail)
        }, status=401)

    try:
        data = AtivicityCreateValidator(request.POST).validate()
    except ValidationError as err:
        return JsonResponse(err.detail, status=400)

    gemini_response = await ia_activity_generate(data["prompt"])

    if user.is_authenticated:
        activity = await Activity.objects.acreate(
            user=user,
            content=gemini_response
        )

        serializer = ActivitySerializer(activity)

        return JsonResponse({"activity": serializer.data}, status=201)

    date = timezone.now()

    return JsonResponse({
        "activity": {
            "id": None,
            "content": gemini_response,
            "user": "None",
            "created_at": date,
            "updated_at": date,
        }
    }, status=201)


class APIActivitiesView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        data = ActivityUpdateValidator(request.data).validate()

        activity = Activity.objects.filter(id=data["id"]).first()
        if not activity:
            return Response({
                "detail": "Atividade não encontrada"
            }, status=404)

        activity.content = data["activity"]
        activity.save()

        serializer = ActivitySerializer(activity)

        return Response({
            "activity": serializer.data
        })

    def get(self, request):
        activities = Activity.objects.filter(user=request.user).order_by("-id")

        serializer = ActivitySerializer(activities, many=True)

        return Response({
            "activities": serializer.data
        })


class APIActivityDocCreate(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = ActivityJSONValidator(request.data).validate()

        path = BASE_DIR / "templates" / "activity_template_1.docx"

        doc = DocxTemplate(path)

        context = {
            "activity": data["activity"],
        }

        doc.render(context)

        # output_dir = BASE_DIR / "atividades"
        # output_dir.mkdir(parents=True, exist_ok=True)
        # doc.save(f"{BASE_DIR}/atividades/atividade.docx")

        buffer = BytesIO()
        doc.save(buffer)

        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"  # noqa: E501
        )

        response["Content-Disposition"] = 'attachment; filename="atividade.docx"'  # noqa: E501
        return response
