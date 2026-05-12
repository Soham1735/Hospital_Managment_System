from django.urls import path
from . import views

app_name = 'hospital'

urlpatterns = [
    path('doctor/patients/', views.doctor_patients, name='doctor_patients'),
    path('doctor/prescriptions/', views.doctor_prescriptions, name='doctor_prescriptions'),
    path('visit/start/<int:appointment_id>/', views.start_visit, name='start_visit'),
    path('patient/<int:patient_id>/history/', views.patient_medical_history, name='patient_medical_history'),
    path('record/<int:record_id>/', views.medical_record_detail, name='medical_record_detail'),
    path('receptionist/register-patient/', views.register_patient, name='register_patient'),
    # Admin Paths
    path('admin/doctors/', views.admin_doctors, name='admin_doctors'),
    path('admin/patients/', views.admin_patients, name='admin_patients'),
    path('admin/departments/', views.admin_departments, name='admin_departments'),
    path('admin/announcements/', views.admin_announcements, name='admin_announcements'),
]
