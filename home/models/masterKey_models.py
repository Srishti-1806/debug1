from django.db import models

class Standards(models.Model):
    id = models.AutoField(primary_key=True)
    standardName = models.CharField(default=None,null = True,  max_length=255)
    courseId = models.CharField(default=None,null = True,  max_length=255)
    courseName = models.TextField(default=None,null = True)
    active = models.IntegerField(default=1)
    change_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Currency(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(default=None, null = True, max_length=255)
    active = models.IntegerField(default=1)
    change_at = models.DateTimeField(auto_now_add=True)
    