from django.urls import path
from . import views

app_name = 'reports'
urlpatterns = [
    path('ventas/', views.report_sales, name='sales'),
    path('inventario/', views.report_inventory, name='inventory'),
]
