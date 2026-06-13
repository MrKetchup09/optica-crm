from django.urls import path
from . import views

app_name = 'appointments'
urlpatterns = [
    path('', views.appointment_list, name='appointment_list'),
    path('nueva/', views.appointment_create, name='appointment_create'),
    path('<int:pk>/editar/', views.appointment_update, name='appointment_update'),
    path('<int:pk>/estado/', views.appointment_status, name='appointment_status'),
    path('api/eventos/', views.calendar_events, name='calendar_events'),
]
