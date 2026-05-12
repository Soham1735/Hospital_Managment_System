from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('my-bills/', views.patient_bills, name='patient_bills'),
    path('manage/', views.manage_bills, name='manage_bills'),
    path('create/', views.create_bill, name='create_bill'),
]
