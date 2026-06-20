from django.db import models
from home.CurrentUserMiddleWare import get_current_user
import datetime

class ZED(models.Model):
    id = models.AutoField(primary_key=True)
    certificationType = models.CharField(max_length=255, null=True, blank=True)
    zedId = models.CharField(max_length=255, null=True, blank=True)
    unitAddress = models.TextField(null=True, blank=True)
    udyamNumber = models.CharField(max_length=255, null=True, blank=True)
    registrationDate = models.CharField(max_length=255, null=True, blank=True)
    state = models.CharField(max_length=255, null=True, blank=True)
    district = models.CharField(max_length=255, null=True, blank=True)
    desktopAssessor = models.ForeignKey('home.ServiceProvider', on_delete=models.SET_NULL, null=True, blank=True, related_name='desktop_zeds')
    desktopAssessorMenDays = models.CharField(max_length=255, null=True, blank=True)
    siteAssessor = models.ForeignKey('home.ServiceProvider', on_delete=models.SET_NULL, null=True, blank=True, related_name='site_zeds')
    siteAssessorMenDays = models.CharField(max_length=255, null=True, blank=True)
    coAssessor = models.ForeignKey('home.ServiceProvider', on_delete=models.SET_NULL, null=True, blank=True, related_name='co_zeds')
    coAssessorMenDays = models.CharField(max_length=255, null=True, blank=True)
    fullName = models.CharField(max_length=255, null=True, blank=True)
    phone = models.CharField(max_length=255, null=True, blank=True)
    email = models.CharField(max_length=255, null=True, blank=True)
    gender = models.CharField(max_length=255, null=True, blank=True)
    enterpriseType = models.CharField(max_length=255, null=True, blank=True)
    modeOfAssessment = models.CharField(max_length=255, null=True, blank=True)
    saAssessmentDate = models.CharField(max_length=255, null=True, blank=True)
    certificationDate = models.CharField(max_length=255, null=True, blank=True)
    ncCount = models.CharField(max_length=255, null=True, blank=True)
    totalPrice = models.FloatField(null=True, blank=True)
    zedCharges = models.FloatField(null=True, blank=True)
    travelCharges = models.FloatField(null=True, blank=True)
    ipCharges = models.FloatField(null=True, blank=True)
    netAmount = models.FloatField(null=True, blank=True)
    payback = models.FloatField(null=True, blank=True)
    ip = models.ForeignKey('home.ServiceProvider', on_delete=models.SET_NULL, null=True, blank=True, related_name='ip_zeds')
    active = models.IntegerField(default=1)
    status = models.IntegerField(default=2)
    statusTree = models.JSONField(default=list, blank=True)
    deactiveReason = models.TextField(null=True, blank=True)
    lastModify = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        user = get_current_user()

        modifier_id = user.id if user and hasattr(user, 'id') else None
        modifier_type = user.__class__.__name__ if user else "CustomUser"

        log_entry = {
            "id": str(modifier_id) if modifier_id else "custom_user",
            "type": modifier_type,
            "date": datetime.datetime.now().isoformat()
        }

        if self.pk:
            if not self.lastModify:
                self.lastModify = []
            self.lastModify.append(log_entry)
        else:
            self.lastModify = [log_entry]

        super().save(*args, **kwargs)
class ZEDCharges(models.Model):
    id = models.AutoField(primary_key=True)
    initial = models.JSONField(default=dict, blank=True)
    surveillance = models.JSONField(default=dict, blank=True)
    lastModify = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        user = get_current_user()

        modifier_id = user.id if user and hasattr(user, 'id') else None
        modifier_type = user.__class__.__name__ if user else "CustomUser"

        log_entry = {
            "id": str(modifier_id) if modifier_id else "custom_user",
            "type": modifier_type,
            "date": datetime.datetime.now().isoformat()
        }

        if self.pk:
            if not self.lastModify:
                self.lastModify = []
            self.lastModify.append(log_entry)
        else:
            self.lastModify = [log_entry]

        super().save(*args, **kwargs)