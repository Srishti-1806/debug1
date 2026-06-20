from django.db import models
from .lead_models import Leads
from django.db.models import JSONField  # If using Django 3.1+; use `from django.contrib.postgres.fields import JSONField` in earlier versions
from .certification_quotation_models import Leads,TenderDetails
import datetime



class CpnMaster(models.Model):
    lead = models.ForeignKey(Leads, null=True, blank=True, on_delete=models.SET_NULL)
    tender = models.ForeignKey(TenderDetails, null=True, blank=True, on_delete=models.SET_NULL)
    number = models.CharField(max_length=20, unique=True)  # <-- change here 
    is_used = models.BooleanField(default=False)  # CPN once used cannot be reused

    def __str__(self):
        return str(self.number)


# ---------------------------------------
# 2) CPN Assignment for each STANDARD
# ---------------------------------------
class CpnAssignment(models.Model):
    standard = models.CharField(max_length=255)
    quotation_type = models.CharField(max_length=50, null=True, blank=True)
    main_cpn = models.ForeignKey(CpnMaster, on_delete=models.CASCADE)
    sub_number = models.IntegerField(null=True, blank=True)  # 1,2,3,4…

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    active = models.IntegerField(default=1)
    enteredBy = models.CharField(max_length=255, null=True, blank=True)

    @property
    def final_cpn(self):
        if self.sub_number:
            return f"{self.main_cpn.number}_{self.sub_number}"
        return f"{self.main_cpn.number}"

    def __str__(self):
        return f"{self.standard} → {self.final_cpn}"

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
    