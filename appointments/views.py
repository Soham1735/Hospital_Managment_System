from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Appointment
from .forms import AppointmentForm
from hospital.models import Patient

@login_required
def book_appointment(request):
    if request.user.role != 'PATIENT':
        messages.error(request, "Only patients can book appointments.")
        return redirect('dashboard:home')
    
    patient = request.user.patient_profile
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = patient
            appointment.save()
            messages.success(request, "Appointment booked successfully! Awaiting approval.")
            return redirect('appointments:patient_history')
    else:
        form = AppointmentForm()
    
    return render(request, 'appointments/book_appointment.html', {'form': form})

@login_required
def patient_history(request):
    if request.user.role != 'PATIENT':
        return redirect('dashboard:home')
    
    patient = request.user.patient_profile
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    return render(request, 'appointments/patient_history.html', {'appointments': appointments})

@login_required
def confirm_appointment(request, appointment_id):
    if request.user.role not in ['DOCTOR', 'ADMIN', 'RECEPTIONIST']:
        messages.error(request, "Unauthorized access.")
        return redirect('dashboard:home')
    
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.status = 'APPROVED'
    appointment.save()
    messages.success(request, f"Appointment for {appointment.patient} confirmed.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:home'))

@login_required
def create_appointment_receptionist(request):
    if request.user.role not in ['RECEPTIONIST', 'ADMIN']:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        patient_id = request.POST.get('patient')
        if form.is_valid() and patient_id:
            appointment = form.save(commit=False)
            appointment.patient = get_object_or_404(Patient, id=patient_id)
            appointment.status = 'APPROVED' # Auto-approve if receptionist books
            appointment.save()
            messages.success(request, f"Appointment booked for {appointment.patient}.")
            return redirect('dashboard:home')
    else:
        form = AppointmentForm()
        patients = Patient.objects.all()
    
    return render(request, 'appointments/book_appointment_receptionist.html', {'form': form, 'patients': patients})

@login_required
def doctor_appointments(request):
    if request.user.role != 'DOCTOR':
        return redirect('dashboard:home')
    
    doctor = request.user.doctor_profile
    appointments = Appointment.objects.filter(doctor=doctor).order_by('-date', '-time')
    return render(request, 'appointments/doctor_appointments.html', {'appointments': appointments})
