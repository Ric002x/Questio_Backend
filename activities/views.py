from io import BytesIO
import os
from pathlib import Path
import uuid
from django.http import JsonResponse
from activities.agent.agent_activity import ia_activity_generate
from activities.models import Activity
from activities.serializers import ActivitySerializer
from activities.validators import AtivicityCreateValidator
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from docxtpl import DocxTemplate
from rest_framework.exceptions import ValidationError
from django.conf import settings
import asyncio
from django.core.files.storage import FileSystemStorage
from setup.utils import get_guest_id
import traceback
from activities.throttle import ActivityCreateThrottle

BASE_DIR = Path(__file__).parent


def save_document(content, prev_doc=None):
    storage = FileSystemStorage(
        settings.MEDIA_ROOT / "activities",
        settings.MEDIA_URL + "activities"
    )

    path = BASE_DIR / "templates" / "activity_template_1.docx"

    doc = DocxTemplate(path)
    doc.render(content)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    if prev_doc:
        storage.delete(prev_doc.split("/")[-1])

    filename = f"{uuid.uuid4()}_atividade.docx"

    saved_name = storage.save(filename, buffer)

    return storage.url(saved_name)


class APIActivityCreateView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ActivityCreateThrottle]

    def get_throttles(self):
        self.activity_throttle = ActivityCreateThrottle()
        return [self.activity_throttle]

    def post(self, request):
        user = request.user

        try:
            data = AtivicityCreateValidator(request.data).validate()
        except ValidationError as err:
            return JsonResponse(err.detail, status=400)

        gemini_response = asyncio.run(ia_activity_generate(data["prompt"]))

        try:
            filename = save_document({"activity": gemini_response})

            filters = {"user": user} if user.is_authenticated else {
                "guest_id": get_guest_id(request)}

            activity = Activity.objects.create(
                content=gemini_response,
                **filters,
                document=filename
            )
        except Exception as err:
            traceback.print_exc()

            if "filename" in locals() and os.path.isfile(filename):
                os.remove(filename)

            return JsonResponse({
                "detail": str(err)
            }, status=500)

        self.activity_throttle.record_success(request)

        serializer = ActivitySerializer(activity)

        return JsonResponse({
            "activity": serializer.data
        }, status=201)


class APIActivitiesView(APIView):
    permission_classes = [AllowAny]

    def put(self, request):
        user = request.user
        data = request.data

        filters = {"user": user} if user.is_authenticated else {
            "guest_id": get_guest_id(request)}

        activity = Activity.objects.filter(
            id=data["activity"]["id"], **filters).first()

        if not activity:
            return JsonResponse({
                "detail": "Atividade não encontrada, "
                " ou não pertecene a este usuário"
            }, status=404)

        activity.content = data["activity"]["content"]
        filename = save_document(data, activity.document)
        activity.document = filename

        activity.save()

        serializer = ActivitySerializer(activity)

        return JsonResponse({
            "activity": serializer.data
        })

    def get(self, request):
        filters = {"user": request.user} if request.user.is_authenticated \
            else {"guest_id": get_guest_id(request)}

        activities = Activity.objects.filter(**filters).order_by("-id")

        serializer = ActivitySerializer(activities, many=True)

        return JsonResponse({
            "activities": serializer.data
        })

    def delete(self, request):
        activity_id = request.query_params.get("id")

        filters = {"user": request.user} if request.user.is_authenticated \
            else {"guest_id": get_guest_id(request)}

        activity = Activity.objects.filter(id=activity_id, **filters).first()

        if not activity:
            return JsonResponse({
                "message": "Atividade não encontrada"
            }, status=404)

        storage = FileSystemStorage(
            settings.MEDIA_ROOT / "activities",
            settings.MEDIA_URL + "activities"
        )

        if activity.document:
            storage.delete(activity.document.split("/")[-1])

        activity.delete()
        return JsonResponse({
            "message": "atividade deletada com sucesso"
        })
