from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

def index(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    return render(request, 'dashboard/index.html')

def about_view(request):
    return render(request, 'dashboard/about.html')

def services_view(request):
    return render(request, 'dashboard/services.html')

from appointments.models import Appointment
from django.utils import timezone

@login_required
def dashboard_home(request):
    user = request.user
    if user.role == 'ADMIN':
        return render(request, 'dashboard/admin_dashboard.html')
    elif user.role == 'DOCTOR':
        today = timezone.now().date()
        appointments = Appointment.objects.filter(doctor=user.doctor_profile, date=today).order_by('time')
        return render(request, 'dashboard/doctor_dashboard.html', {'appointments': appointments})
    elif user.role == 'RECEPTIONIST':
        return render(request, 'dashboard/receptionist_dashboard.html')
    elif user.role == 'PATIENT':
        return render(request, 'dashboard/patient_dashboard.html')
    else:
        return render(request, 'dashboard/patient_dashboard.html')
