from django.urls import path
from . import views

app_name = 'billing'
urlpatterns = [
    path('', views.invoice_list, name='invoice_list'),
    path('generar/<int:sale_pk>/', views.generate_invoice, name='generate_invoice'),
    path('<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('<int:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
]
