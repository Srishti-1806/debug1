from django.db import models
from .lead_models import Leads
from .tender_models import TenderDetails
import datetime
from django.db.models import JSONField  # If using Django 3.1+; use `from django.contrib.postgres.fields import JSONField` in earlier versions



class CertificationStep(models.Model):
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE,null=True, blank=True)
    tender = models.ForeignKey(TenderDetails, null=True, blank=True, on_delete=models.SET_NULL)

    active = models.IntegerField(default=1)
    B001 = JSONField(default=list)
    B001C = JSONField(default=list)
    quotation = JSONField(default=list)
    B012 = JSONField(default=list)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_modify = models.JSONField(default=list)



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
    