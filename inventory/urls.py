from django.urls import path
from . import views

app_name = 'inventory'
urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('nuevo/', views.product_create, name='product_create'),
    path('<int:pk>/editar/', views.product_update, name='product_update'),
    path('ajuste/', views.stock_adjust, name='stock_adjust'),
    path('kardex/', views.kardex, name='kardex'),
    path('transferencias/', views.transfer_list, name='transfer_list'),
    path('transferencias/nueva/', views.transfer_create, name='transfer_create'),
    path('transferencias/<int:pk>/<str:action>/', views.transfer_action, name='transfer_action'),
]
