from django.contrib import admin
from .models import Sale, SaleItem

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['sale_number', 'customer', 'branch', 'total', 'status', 'created_at']
    list_filter = ['status', 'branch']
    inlines = [SaleItemInline]
    readonly_fields = ['sale_number']
