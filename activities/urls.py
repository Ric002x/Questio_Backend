from django.urls import path
from activities import views

app_name = "activities"

urlpatterns = [
    path("criar", view=views.APIActivityCreateView.as_view(), name="create"),
    path("", view=views.APIActivitiesView.as_view(), name="read-update"),
]
