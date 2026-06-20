from django.db import models
from .lead_models import Leads

class TenderDetails(models.Model):
    # lead = models.ForeignKey(Leads, on_delete=models.CASCADE, null=True, blank=True)
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE)
    tender_portal = models.CharField(max_length=255)  # Name of the portal
    organization_name = models.CharField(max_length=255)
    tender_no = models.CharField(max_length=100)
    tender_receiving_date = models.DateField()
    tender_fee = models.DecimalField(max_digits=10, decimal_places=2)
    website_registration_charges = models.DecimalField(max_digits=10, decimal_places=2)
    emd_amount = models.DecimalField(max_digits=10, decimal_places=2)
    emd_no = models.CharField(max_length=100)
    mode_of_tender = models.CharField(max_length=50, choices=[("Online", "Online"), ("Offline", "Offline")])
    standard = models.CharField(default=None, null = True,max_length=255)

    tender_filling_date = models.DateField()
    tender_due_date = models.DateField()
    tender_value = models.DecimalField(max_digits=15, decimal_places=2)
    quoted_value = models.DecimalField(max_digits=15, decimal_places=2)
    tender_opening_date = models.DateField()
    ip = models.CharField(default=None, null = True,max_length=255)
    current_status = models.CharField(max_length=255)
    enteredBy = models.CharField(default=None, null = True,max_length=255)

    active = models.IntegerField(default=1)
    reason_of_lost = models.TextField(blank=True, null=True)

    
    deactiveReason = models.TextField(default=None, null = True)
    lastModify = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

