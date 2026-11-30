from django.urls import path
from activities import views

app_name = "activities"

urlpatterns = [
    path("create", view=views.activities_create, name="create"),
    path("", view=views.APIActivitiesView.as_view(), name="read-update"),
    path("doc", view=views.APIActivityDocCreate.as_view(), name="doc"),
]
