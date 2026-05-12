from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from authentication.models import User
from .models import Patient, Doctor, MedicalRecord, Prescription, Announcement, Department
from .forms import MedicalRecordForm, PrescriptionForm, PatientRegistrationForm
from appointments.models import Appointment

@login_required
def register_patient(request):
    if request.user.role not in ['RECEPTIONIST', 'ADMIN']:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            # Create User
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                role='PATIENT'
            )
            # Create Patient Profile
            patient = form.save(commit=False)
            patient.user = user
            patient.save()
            messages.success(request, f"Patient {user.get_full_name()} registered successfully.")
            return redirect('dashboard:home')
    else:
        form = PatientRegistrationForm()
    
    return render(request, 'hospital/receptionist/register_patient.html', {'form': form})

@login_required
def doctor_patients(request):
    if request.user.role != 'DOCTOR':
        return redirect('dashboard:home')
    
    doctor = request.user.doctor_profile
    # Patients who have had appointments with this doctor
    patient_ids = Appointment.objects.filter(doctor=doctor).values_list('patient', flat=True).distinct()
    patients = Patient.objects.filter(id__in=patient_ids)
    return render(request, 'hospital/doctor_patients.html', {'patients': patients})

@login_required
def doctor_prescriptions(request):
    if request.user.role != 'DOCTOR':
        return redirect('dashboard:home')
    
    doctor = request.user.doctor_profile
    records = MedicalRecord.objects.filter(doctor=doctor).order_by('-created_at')
    return render(request, 'hospital/doctor_prescriptions.html', {'records': records})

@login_required
def start_visit(request, appointment_id):
    if request.user.role != 'DOCTOR':
        return redirect('dashboard:home')
    
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=request.user.doctor_profile)
    
    if request.method == 'POST':
        record_form = MedicalRecordForm(request.POST, request.FILES)
        prescription_form = PrescriptionForm(request.POST)
        
        if record_form.is_valid() and prescription_form.is_valid():
            record = record_form.save(commit=False)
            record.doctor = request.user.doctor_profile
            record.patient = appointment.patient
            record.save()
            
            prescription = prescription_form.save(commit=False)
            prescription.record = record
            prescription.save()
            
            # Update appointment status
            appointment.status = 'COMPLETED'
            appointment.save()
            
            messages.success(request, f"Visit completed for {appointment.patient}.")
            return redirect('dashboard:home')
    else:
        record_form = MedicalRecordForm(initial={'patient': appointment.patient, 'doctor': request.user.doctor_profile})
        prescription_form = PrescriptionForm()
        
    return render(request, 'hospital/start_visit.html', {
        'record_form': record_form,
        'prescription_form': prescription_form,
        'appointment': appointment
    })

@login_required
def patient_medical_history(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    # Check permissions: Admin, Doctor (if they've seen the patient), or the Patient themselves
    if not (request.user.role == 'ADMIN' or 
            (request.user.role == 'DOCTOR' and Appointment.objects.filter(doctor=request.user.doctor_profile, patient=patient).exists()) or
            (request.user.role == 'PATIENT' and request.user.patient_profile == patient)):
        messages.error(request, "Unauthorized access to medical history.")
        return redirect('dashboard:home')
    
    records = MedicalRecord.objects.filter(patient=patient).order_by('-created_at')
    return render(request, 'hospital/patient_medical_history.html', {'patient': patient, 'records': records})

@login_required
def medical_record_detail(request, record_id):
    record = get_object_or_404(MedicalRecord, id=record_id)
    # Similar permission check
    if not (request.user.role == 'ADMIN' or 
            (request.user.role == 'DOCTOR' and record.doctor == request.user.doctor_profile) or
            (request.user.role == 'PATIENT' and record.patient == request.user.patient_profile)):
        messages.error(request, "Unauthorized access to record details.")
        return redirect('dashboard:home')
        
    return render(request, 'hospital/medical_record_detail.html', {'record': record})

# Admin Management Views
@login_required
def admin_doctors(request):
    if request.user.role != 'ADMIN':
        return redirect('dashboard:home')
    doctors = Doctor.objects.all()
    return render(request, 'hospital/admin/manage_doctors.html', {'doctors': doctors})

@login_required
def admin_patients(request):
    if request.user.role != 'ADMIN':
        return redirect('dashboard:home')
    patients = Patient.objects.all()
    return render(request, 'hospital/admin/manage_patients.html', {'patients': patients})

@login_required
def admin_departments(request):
    if request.user.role != 'ADMIN':
        return redirect('dashboard:home')
    departments = Department.objects.all()
    return render(request, 'hospital/admin/manage_departments.html', {'departments': departments})

@login_required
def admin_announcements(request):
    if request.user.role != 'ADMIN':
        return redirect('dashboard:home')
    announcements = Announcement.objects.all().order_by('-created_at')
    return render(request, 'hospital/admin/manage_announcements.html', {'announcements': announcements})
