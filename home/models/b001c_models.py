from django.db import models
from .lead_models import Leads
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

class B001CForm(models.Model):
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE)
    temp_number = models.TextField(null=True, blank=True)
    b001c_version = models.CharField(max_length=100, null=True, blank=True)
    standard_key = models.CharField(max_length=20, null=True, blank=True)  # New field
    readonlyy = models.IntegerField(default=0)   # 0 = editable, 1 = readonly    # Form sections (as before)
    header = models.JSONField(default=list)
    header_annex1 = models.JSONField(default=list)
    header_annex2 = models.JSONField(default=list)
    header_appendix1 = models.JSONField(default=list)
    CE_MARKING = models.JSONField(default=list)
    CERTIN = models.JSONField(default=list)
    EMS = models.JSONField(default=list)
    FSMS = models.JSONField(default=list)
    OHSMS = models.JSONField(default=list)
    ISMS = models.JSONField(default=list)
    PIMS = models.JSONField(default=list)
    AIMS = models.JSONField(default=list)
    MDQMS = models.JSONField(default=list)
    BCMS = models.JSONField(default=list)
    IT_SMS = models.JSONField(default=list)
    ENMS = models.JSONField(default=list)
    MDQMS = models.JSONField(default=list)
    FSSAI = models.JSONField(default=list)
    HACCP = models.JSONField(default=list)
    footer = models.JSONField(default=list)
    standard = models.JSONField(default=list)
    password = models.CharField(max_length=100, blank=True, null=True)

    # Status
    b001c_iso_status = models.CharField(max_length=100, null=True, blank=True)
    b001c_fssai_status = models.CharField(max_length=100, null=True, blank=True)
    b001c_cemarking_status = models.CharField(max_length=100, null=True, blank=True)
    b001c_certin_status = models.CharField(max_length=100, null=True, blank=True)
    status_reason = models.JSONField(default=list)

    # Generic Foreign Key for enteredBy (can be a Lead or a CustomUser)
    entered_by_content_type = models.ForeignKey(ContentType, on_delete=models.SET_NULL, null=True, blank=True)
    entered_by_object_id = models.PositiveIntegerField(null=True, blank=True)
    enteredBy = GenericForeignKey('entered_by_content_type', 'entered_by_object_id')
    last_modify = models.JSONField(default=list)

    # Other metadata
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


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
    