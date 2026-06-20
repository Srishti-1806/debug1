from django.db import models
from .user_models import CustomUser

class Accreditation(models.Model):
    name = models.CharField(max_length=255, unique=True)
    active = models.IntegerField(default=1)
    
class CodeMatrix(models.Model):
    iafCode = models.CharField(default=None, null = True,max_length=255)
    iafDesc = models.CharField(default=None, null = True,max_length=255)
    naceCode = models.CharField(default=None, null = True,max_length=255)
    naceDesc = models.CharField(default=None, null = True,max_length=255)
    qms = models.JSONField(default=dict)
    qualification = models.JSONField(default=list)
    enteredBy = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
class BCcode(models.Model):
    code = models.CharField(default=None, null = True,max_length=255)
    desc = models.CharField(default=None, null = True,max_length=255)
    iafCode = models.JSONField(default=list)
    naceCode = models.JSONField(default=list)
    nace2Sectors = models.JSONField(default=dict, null=True, blank=True)
    ems = models.CharField(default=None, null = True,max_length=255)
    ohsms = models.CharField(default=None, null = True,max_length=255)
    bcCode = models.CharField(default=None, null = True,max_length=255)
    commonOhsHazards = models.TextField(default=None, null = True)
    knowledgeSkills = models.TextField(default=None, null=True)
    commonEnvAspects = models.TextField(default=None, null = True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    enteredBy = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)

class ITScheme(models.Model):
    standard = models.CharField(default=None, null = True,max_length=255)
    accreditation = models.JSONField(default=list)
    weightage = models.JSONField(default=list)
    knowledgeCode = models.JSONField(default=list)
    enteredBy = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Technical(models.Model):
    standard = models.JSONField(default=list)
    matrix = models.JSONField(default=list)
    enteredBy = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
class FoodCluster(models.Model):
    cluster = models.CharField(default=None, null = True,max_length=255)
    category = models.JSONField(default=dict)
    subMatrix = models.JSONField(default=list)
    weightage = models.JSONField(default=list)
    enteredBy = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
