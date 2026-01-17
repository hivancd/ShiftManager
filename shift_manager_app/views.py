
from django.shortcuts import render
from .models import Day, Event
from datetime import datetime
from .utils import EventCalendar
from django.views.decorators.http import require_GET
from django.http import JsonResponse

def calendar_view(request):
    return render(request, "shift_manager_app/calendar.html")

@require_GET
def events_api(request):
    events = Event.objects.all()

    data = []
    for event in events:
        data.append({
            "id": event.id,
            "title": event.title,
            "start": event.start.isoformat(),
            "end": event.end.isoformat() if event.end else None,
            "allDay": event.all_day,
        })

    return JsonResponse(data, safe=False)