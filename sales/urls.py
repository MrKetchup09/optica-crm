from django.urls import path
from . import views

app_name = 'sales'
urlpatterns = [
    path('', views.sale_list, name='sale_list'),
    path('pos/', views.pos, name='pos'),
    path('crear/', views.sale_create, name='sale_create'),
    path('<int:pk>/', views.sale_detail, name='sale_detail'),
    path('api/clientes/', views.customer_search_api, name='customer_search_api'),
    path('api/productos/', views.product_search_api, name='product_search_api'),
]
