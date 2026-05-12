from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Billing, Payment
from .forms import BillingForm, PaymentForm

@login_required
def create_bill(request):
    if request.user.role not in ['RECEPTIONIST', 'ADMIN']:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        form = BillingForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.grand_total = bill.total_amount + bill.tax_amount - bill.discount_amount
            bill.save()
            messages.success(request, f"Bill created for {bill.patient}.")
            return redirect('billing:manage_bills')
    else:
        form = BillingForm()
    
    return render(request, 'billing/create_bill.html', {'form': form})

@login_required
def manage_bills(request):
    if request.user.role not in ['RECEPTIONIST', 'ADMIN']:
        return redirect('dashboard:home')
    
    bills = Billing.objects.all().order_by('-created_at')
    return render(request, 'billing/manage_bills.html', {'bills': bills})

@login_required
def patient_bills(request):
    if request.user.role != 'PATIENT':
        return redirect('dashboard:home')
    
    patient = request.user.patient_profile
    bills = Billing.objects.filter(patient=patient).order_by('-created_at')
    return render(request, 'billing/patient_bills.html', {'bills': bills})
