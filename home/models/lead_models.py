from django.db import models
from home.CurrentUserMiddleWare import get_current_user
import datetime


class Leads(models.Model):
    id = models.AutoField(primary_key=True)
    first_name = models.CharField(default=None, null = True, max_length=255)
    middle_name = models.CharField(default=None, null = True, max_length=255)
    last_name = models.CharField(default=None, null = True, max_length=255)
    gender = models.CharField(default=None, null = True, max_length=255)
    phone = models.CharField(default=None,null = True,  max_length=255)
    email = models.CharField(default=None,null = True,  max_length=255)
    country = models.CharField(default=None, null = True,max_length=255)
    company_name = models.TextField(null = True,)
    designation = models.CharField(default=None, null = True,max_length=255)
    enquiry = models.CharField(default=None, null = True,max_length=255)
    tenderPortal = models.CharField(default=None, null = True,max_length=255)
    tenderID = models.CharField(default=None, null = True,max_length=255)
    standard = models.JSONField(default=list)
    accreditation_comment = models.CharField(default=None, null = True,max_length=255)
    certInQuestionnare = models.CharField(default=None, null = True,max_length=255)
    reference = models.CharField(default=None, null = True,max_length=255)
    comment = models.CharField(default=None, null = True,max_length=255)
    status = models.CharField(default=None, null = True,max_length=255)
    ip = models.CharField(default=None, null = True,max_length=255)
    traintype = models.CharField(default=None, null = True,max_length=255)
    trainSubtype = models.CharField(default=None, null = True,max_length=255)
    enteredBy = models.CharField(default=None, null = True,max_length=255)
    assignedTo = models.CharField(default=None, null = True,max_length=255)
    assignedToleader = models.CharField(default=None, null = True,max_length=255)
    reassign = models.CharField(default=None, null = True,max_length=255)
    review = models.CharField(default=None, null = True,max_length=255)
    market_form = models.CharField(default=None, null = True,max_length=255)
    directType = models.CharField(default=None, null = True,max_length=255)
    auditMode = models.CharField(default=None, null = True,max_length=255)
    auditReason = models.CharField(default=None, null = True,max_length=255)
    currency = models.CharField(default=None, null = True,max_length=255)
    totalAmount = models.CharField(default=None, null = True,max_length=255)
    paidAmount = models.CharField(default=None, null = True,max_length=255)
    unpaidAmount = models.CharField(default=None, null = True,max_length=255)
    payment_record = models.TextField(default=None, null = True)
    # student = models.CharField(default=None, null = True,max_length=255)
    # batch = models.CharField(default=None, null = True,max_length=255)
    # batchNo = models.TextField(default=None, null = True)
    state = models.CharField(default=None, null = True,max_length=255)
    district = models.CharField(default=None, null = True,max_length=255)
    pincode = models.CharField(default=None, null = True,max_length=255)
    # uid = models.CharField(default=None, null = True,max_length=255)
    payment = models.TextField(default=None, null = True)
    # exam = models.CharField(default=0, null = True,max_length=255)
    active = models.IntegerField(default=1)
    lostReason = models.TextField(default=None, null = True)
    deactiveReason = models.TextField(default=None, null = True)
    lastModify = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def save(self, *args, **kwargs):
        # By default, log as CustomUser
        modified_by_service_provider = kwargs.pop('modified_by_service_provider', False)
        if modified_by_service_provider:
            modifier_id = getattr(self.lead, 'id', None)
            modifier_type = self.lead.__class__.__name__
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
            if not self.lastModify:
                self.lastModify = []
            self.lastModify.append(log_entry)
        else:
            self.lastModify = [log_entry]
        super().save(*args, **kwargs)
    
class ConvertedLeads(models.Model):
    id = models.AutoField(primary_key=True)
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE)
    cpn = models.CharField(default=None, null = True, max_length=255)
    standard = models.CharField(default=None, null = True, max_length=255)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)


class LeadDoc(models.Model):
    id = models.AutoField(primary_key=True)
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE)
    crf = models.JSONField(default=list)
    jif = models.JSONField(default=list)
    questionnaire = models.JSONField(default=list)
    workbook = models.JSONField(default=list)
    pca = models.JSONField(default=list)
    ptf = models.JSONField(default=list)
    proof = models.JSONField(default=list)
    signature = models.JSONField(default=list)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)



class TrainingLeads(models.Model):
    id = models.AutoField(primary_key=True)
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE)
    student = models.IntegerField(default=0,null=True)
    batch = models.IntegerField(default=0,null=True)
    batchNo = models.CharField(default=None,null = True,  max_length=255)
    uid = models.CharField(default=None,null = True,  max_length=255)
    exam = models.IntegerField(default=0,null=True)
    result = models.IntegerField(default=0,null=True)
    certificate = models.IntegerField(default=0,null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    