from django.core.management.base import BaseCommand
from authentication.models import User
from hospital.models import Department, Doctor, Patient, Receptionist
from appointments.models import Appointment
from billing.models import Billing
from django.utils import timezone
import random
import datetime

class Command(BaseCommand):
    help = 'Seeds initial data for the HMS'

    def handle(self, *args, **kwargs):
        # Create Departments
        depts = ['Cardiology', 'Neurology', 'Pediatrics', 'Orthopedics', 'Emergency', 'Radiology']
        dept_objs = []
        for name in depts:
            dept, created = Department.objects.get_or_create(name=name, defaults={'description': f'Specialized {name} department.'})
            dept_objs.append(dept)
            self.stdout.write(f"Department {name} created.")

        # Create Admin
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@hms.com', 'admin123', role='ADMIN')
            self.stdout.write("Admin user created.")

        # Create Doctors
        for i in range(1, 4):
            username = f'doctor{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username, f'doc{i}@hms.com', 'pass123', role='DOCTOR', first_name=f'Dr. Doc{i}')
                Doctor.objects.create(
                    user=user,
                    department=random.choice(dept_objs),
                    qualification='MBBS, MD',
                    experience_years=random.randint(5, 20),
                    available_days='Mon, Wed, Fri'
                )
                self.stdout.write(f"Doctor {username} created.")

        # Create Receptionist
        if not User.objects.filter(username='recep').exists():
            user = User.objects.create_user('recep', 'recep@hms.com', 'pass123', role='RECEPTIONIST', first_name='Receptionist')
            Receptionist.objects.create(user=user)
            self.stdout.write("Receptionist created.")

        # Create Patients
        for i in range(1, 4):
            username = f'patient{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username, f'patient{i}@hms.com', 'pass123', role='PATIENT', first_name=f'Patient {i}')
                Patient.objects.create(
                    user=user,
                    blood_group=random.choice(['A+', 'B+', 'O+', 'AB+']),
                    dob='1990-01-01'
                )
                self.stdout.write(f"Patient {username} created.")

        # Create Sample Appointments
        all_doctors = Doctor.objects.all()
        all_patients = Patient.objects.all()
        
        if all_doctors.exists() and all_patients.exists():
            for i in range(5):
                Appointment.objects.create(
                    patient=random.choice(all_patients),
                    doctor=random.choice(all_doctors),
                    date=timezone.now().date(),
                    time=datetime.time(9 + i, 0),
                    reason='Routine checkup',
                    status=random.choice(['PENDING', 'APPROVED'])
                )
            self.stdout.write("Sample appointments created.")

        # Create Sample Bills
        for patient in all_patients:
            Billing.objects.get_or_create(
                patient=patient,
                defaults={
                    'total_amount': 500.00,
                    'grand_total': 500.00,
                    'status': 'UNPAID',
                    'due_date': timezone.now().date() + datetime.timedelta(days=7)
                }
            )
        self.stdout.write("Sample billing data created.")
