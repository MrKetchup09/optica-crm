from django.contrib import admin
from .models import Customer

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'doc_number', 'phone', 'branch']
    search_fields = ['first_name', 'last_name', 'doc_number']
    list_filter = ['branch', 'doc_type']
