from django.db import models
from .lead_models import Leads
from .tender_models import TenderDetails
import datetime
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

class CertificationQuotationForm(models.Model):
    lead = models.ForeignKey(Leads, null=True, blank=True, on_delete=models.SET_NULL)
    tender = models.ForeignKey(TenderDetails, null=True, blank=True, on_delete=models.SET_NULL)
    cpn_json = models.JSONField(default=dict)

    quotation_type = models.CharField(max_length=50,null=True, blank=True)  
    reference_no = models.CharField(max_length=100,null=True, blank=True)

    quotation_json = models.JSONField(default=dict)
    password = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    active = models.IntegerField(default=1)
    word_file = models.FileField(upload_to="quotations/word/", null=True, blank=True)
    pdf_file = models.FileField(upload_to="quotations/pdf/", null=True, blank=True)
    signature_file = models.FileField(upload_to="quotations/signature/", null=True, blank=True)
    stamp_file = models.FileField(upload_to="quotations/stamp/", null=True, blank=True)
    client_signed_file = models.FileField(upload_to="quotations/final_signed/", null=True, blank=True)

    # ⭐ status field added here
    status = models.IntegerField(default=1,null=True, blank=True)
    # pending / completed / approved / rejected etc.
    enteredBy = models.CharField(default=None, null = True,max_length=255)

    last_modify = models.JSONField(default=list)

    def __str__(self):
        return f"{self.reference_no} - {self.quotation_type}"

def save(self, *args, **kwargs):
        # By default, log as CustomUser
        modified_by_service_provider = kwargs.pop('modified_by_service_provider', False)
        if modified_by_service_provider:
            modifier_id = getattr(self.lead, 'id', None)
            modifier_type = self.lead.__class__.__name__
        else:
            modifier_id = None  # You can pass CustomUser id if available
            modifier_type = "CustomUser"

        log_entry = {
            "id": str(modifier_id) if modifier_id else "custom_user",
            "type": modifier_type,
            "date": datetime.datetime.now().isoformat()
        }
        if self.pk:
            if not self.last_modify:
                self.last_modify = []
            self.last_modify.append(log_entry)
        else:
            self.last_modify = [log_entry]
        super().save(*args, **kwargs)
    