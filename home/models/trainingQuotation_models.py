from django.db import models
from .serviceProvider_models import ServiceProvider

class TrainingQuotation(models.Model):
    id = models.AutoField(primary_key=True)
    corporate = models.ForeignKey(ServiceProvider, on_delete=models.SET_NULL, null=True, blank=True)
    quotationNo = models.CharField(default=None,null = True,  max_length=255)
    template = models.CharField(default=None,null = True,  max_length=255)
    currency = models.CharField(default=None,null = True,  max_length=255)
    address = models.CharField(default=None,null = True,  max_length=255)
    quotationType = models.CharField(default=None,null = True,  max_length=255)
    revisedRef = models.CharField(default=None,null = True,  max_length=255)
    documentPath = models.TextField(default=None, null = True)
    proposal = models.TextField(default=None, null = True)
    tandc = models.TextField(default=None, null = True)
    active = models.IntegerField(default=1)
    deactiveReason = models.TextField(default=None, null = True)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

class TrainingQuotationItems(models.Model):
    id = models.AutoField(primary_key=True)
    quotationNo = models.ForeignKey(TrainingQuotation, on_delete=models.CASCADE)
    standard = models.CharField(default=None,null = True,  max_length=255)
    trainingType = models.CharField(default=None,null = True,  max_length=255)
    accrediation = models.CharField(default=None,null = True,  max_length=255)
    days = models.CharField(default=None,null = True,  max_length=255)
    deligates = models.CharField(default=None,null = True,  max_length=255)
    cost = models.CharField(default=None,null = True,  max_length=255)
    paidAmount = models.CharField(default=None, null = True,max_length=255)
    unpaidAmount = models.CharField(default=None, null = True,max_length=255)
    payment_record = models.TextField(default=None, null = True)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
