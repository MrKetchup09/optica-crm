from django.urls import path
from . import views

app_name = 'optometry'
urlpatterns = [
    path('nuevo/<int:customer_pk>/', views.exam_create, name='exam_create'),
    path('<int:pk>/', views.exam_detail, name='exam_detail'),
]
