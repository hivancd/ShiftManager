# utils.py
import calendar
from datetime import date
from django.utils.safestring import mark_safe

class EventCalendar(calendar.HTMLCalendar):
    def __init__(self):
        super().__init__()
        # self.events = events

    # def formatday(self, day, weekday):
    #     # events_per_day = self.events.filter(start_date__day=day)
    #     events_html = ""

    #     # for event in events_per_day:
    #     #     events_html += f"<li>{event.title}</li>"

    #     if day != 0:
    #         return f"<td><span class='date'>{day}</span><ul>{events_html}</ul></td>"
    #     return "<td></td>"

    # def formatmonth(self, year, month):
    #     events = self.events.filter(start_date__year=year, start_date__month=month)
    #     self.events = events
    #     return super().formatmonth(year, month)
