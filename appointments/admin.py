from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'date', 'time', 'status', 'branch']
    list_filter = ['status', 'date', 'branch']
    search_fields = ['customer__first_name', 'customer__last_name']
