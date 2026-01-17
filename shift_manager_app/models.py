from django.db import models
from datetime import date

class ShiftCalendar(models.Model):
	days = models.PositiveIntegerField()

# Clase OBSOLETA!!!???
class Day(models.Model):
	date = models.DateField()
	shift1 = models.PositiveIntegerField(default=8)
	shift2 = models.PositiveIntegerField(default=8)
	shift3 = models.PositiveIntegerField(default=8)

	def clean(self):
		if (self.shift1 + self.shift2 + self.shift3) != 24:
			from django.core.exceptions import ValidationError
			raise ValidationError('The hours of the shift do not sum 24 hours')

class Shift(models.Model):
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    duration = models.DurationField()
    
class Doctor(models.Model):
	name = models.CharField(max_length=100)
	unavailable_shifts = models.ManyToManyField(Shift, blank=True, related_name='unavailable_doctors')
	worked_hours = models.PositiveIntegerField(default=0)
	limit_hours = models.PositiveIntegerField(default=40)
	# record can be implemented as a JSONField or another related model if needed
	# record = models.JSONField(default=list, blank=True)

class Event(models.Model):
    title = models.CharField(max_length=200)
    start = models.DateTimeField()
    end = models.DateTimeField(null=True, blank=True)
    all_day = models.BooleanField(default=False)

    def __str__(self):
        return self.title