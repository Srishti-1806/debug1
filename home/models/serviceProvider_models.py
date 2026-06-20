from django.db import models
from home.CurrentUserMiddleWare import get_current_user
import datetime

from home.CurrentUserMiddleWare import get_current_user

class ServiceProvider(models.Model):
    id = models.AutoField(primary_key=True)
    serviceType = models.JSONField(default=list)
    name = models.CharField(default=None, null = True, max_length=255)
    email = models.CharField(default=None,null = True,  max_length=255)
    phone = models.CharField(default=None,null = True,  max_length=255)
    company = models.CharField(default=None,null = True,  max_length=255)
    gender = models.CharField(default=None,null = True,  max_length=255)
    module = models.CharField(default=None,null = True,  max_length=255)
    category = models.CharField(default=None,null = True,  max_length=255)
    country = models.CharField(default=None,null = True,  max_length=255)
    state = models.CharField(default=None,null = True,  max_length=255)
    currency = models.CharField(default=None,null = True,  max_length=255)
    createdBy = models.CharField(default=None,null = True,  max_length=255)
    attachments = models.CharField(default=None,null = True,  max_length=255)
    gst = models.CharField(default=None,null = True,  max_length=255)
    rates = models.TextField(default=None, null = True)
    raRate = models.JSONField(default=list)
    msbRate = models.JSONField(default=list)
    satelliteRate = models.JSONField(default=list)
    auditorRate = models.JSONField(default=list)
    tutorRate = models.JSONField(default=list)
    assessorZedRate = models.JSONField(default=list)
    cdrRate = models.JSONField(default=list)
    surveyorRate = models.JSONField(default=list)
    ipZedRate = models.JSONField(default=list)
    cdr = models.TextField(default=None, null = True)
    RAType = models.TextField(default=None, null = True)
    working = models.IntegerField(default=2)
    websiteRA = models.TextField(default=None, null = True)
    workingReason = models.TextField(default=None, null = True)
    lastWorkingDate = models.DateField(default=None, null = True)
    active = models.IntegerField(default=1)
    deactiveReason = models.TextField(default=None, null = True)
    address = models.TextField(default=None, null = True)
    formId = models.TextField(default=None, null = True)
    password = models.TextField(default=None, null = True)
    language = models.TextField(default=None, null = True)
    last_modify = models.JSONField(default=list)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # By default, log as CustomUser
        modified_by_service_provider = kwargs.pop('modified_by_service_provider', False)
        if modified_by_service_provider:
            modifier_id = getattr(self.serviceProvider, 'id', None)
            modifier_type = self.serviceProvider.__class__.__name__
        else:
            user = get_current_user()
            modifier_id = user.id if user and hasattr(user, 'id') else None
            modifier_type = user.__class__.__name__ if user else "CustomUser"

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
    
class IPRates(models.Model):
    id = models.AutoField(primary_key=True)
    serviceProvider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE)
    standard = models.CharField(default=None, null = True, max_length=255)
    accreditation = models.CharField(default=None,null = True,  max_length=255)
    rates = models.JSONField(default=list)
    status = models.IntegerField(default=1)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ProviderData(models.Model):
    id = models.AutoField(primary_key=True)
    serviceProvider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE)
    full_name =  models.CharField(default=None, null = True, max_length=255)
    prefix =  models.CharField(default=None, null = True, max_length=255)
    email =  models.EmailField(default=None, null = True, max_length=255)
    phone =  models.CharField(default=None, null = True, max_length=255)
    dob =  models.DateField(null=True, blank=True, default=None)
    nationality =  models.CharField(default=None, null = True, max_length=255)
    gender =  models.CharField(default=None, null = True, max_length=255)
    enroll =  models.CharField(default=None, null = True, max_length=255)
    computerSkill =  models.CharField(default=None, null = True, max_length=255)
    language_skills =  models.CharField(default=None, null = True, max_length=255)
    la_status =  models.CharField(default=None, null = True, max_length=255)
    la_standard =  models.CharField(default=None, null = True, max_length=255)
    la_reg_no =  models.CharField(default=None, null = True, max_length=255)
    la_issue_date =  models.DateField(null=True, blank=True, default=None)
    totalExperience =  models.CharField(default=None, null = True, max_length=255)
    org =  models.TextField(default=None, null = True)
    participate =  models.TextField(default=None, null = True)
    reviewer =  models.TextField(default=None, null = True)
    author =  models.TextField(default=None, null = True)
    acknowledgment =  models.IntegerField(default=1)
    codesMatrix =  models.JSONField(default=list)
    role =  models.JSONField(default=list)
    education =  models.JSONField(default=list)
    experience =  models.JSONField(default=list)
    comm =  models.JSONField(default=dict)
    perm =  models.JSONField(default=dict)
    files =  models.JSONField(default=dict)
    status = models.IntegerField(default=0)
    last_modify = models.JSONField(default=list)
    active = models.IntegerField(default=1)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # By default, log as CustomUser
        modified_by_service_provider = kwargs.pop('modified_by_service_provider', False)
        if modified_by_service_provider:
            modifier_id = getattr(self.serviceProvider, 'id', None)
            modifier_type = self.serviceProvider.__class__.__name__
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

