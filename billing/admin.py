from django.contrib import admin
from .models import Invoice

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'customer', 'branch', 'total', 'is_void', 'created_at']
    list_filter = ['is_void', 'branch']
    readonly_fields = ['invoice_number', 'pdf_file', 'qr_code']
