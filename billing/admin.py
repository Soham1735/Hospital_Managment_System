from django.contrib import admin
from .models import Billing, Payment

@admin.register(Billing)
class BillingAdmin(admin.ModelAdmin):
    list_display = ['id', 'patient', 'grand_total', 'status', 'due_date']
    list_filter = ['status', 'due_date']
    search_fields = ['patient__user__username']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['bill', 'amount', 'payment_method', 'payment_date']
    list_filter = ['payment_method']
