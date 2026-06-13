from django.contrib import admin
from .models import Product, Category, BranchStock, StockMovement, StockTransfer

admin.site.register(Category)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'product_type', 'sale_price', 'is_active']
    list_filter = ['product_type', 'is_active', 'category']
    search_fields = ['name', 'code']

admin.site.register(BranchStock)
admin.site.register(StockMovement)
admin.site.register(StockTransfer)
