from django.urls import path
from .views import *

urlpatterns = [
    path("calendar/", calendar_view, name="calendar"),
    path("api/events/", events_api, name="events_api"),
]
