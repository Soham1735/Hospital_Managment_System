from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('book/', views.book_appointment, name='book_appointment'),
    path('history/', views.patient_history, name='patient_history'),
    path('confirm/<int:appointment_id>/', views.confirm_appointment, name='confirm_appointment'),
    path('doctor/all/', views.doctor_appointments, name='doctor_appointments'),
    path('receptionist/book/', views.create_appointment_receptionist, name='book_appointment_receptionist'),
]
