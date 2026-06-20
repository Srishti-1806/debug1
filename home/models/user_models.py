from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class CustomUser(AbstractUser):
    user_type_data = ((1, "Admin"), (2, "Sales"),(3, "Opeartions"), (5, "Qualification"), (7, "Auditor"))
    user_type = models.TextField(default=1, choices=user_type_data)
    user_type_detail = models.TextField(default=None, null = True)
    TL = models.CharField(default=None, null = True, max_length=255)
    type = models.CharField(default=None, null = True, max_length=255)
    phone = models.CharField(default=None, null = True,max_length=255)
    batch_create = models.CharField(default=None, null = True, max_length=255)
    workField = models.CharField(default=None, null = True, max_length=255)
    securityKey = models.CharField(default=None, null = True, max_length=255)
    signature = models.CharField(default=None, null = True, max_length=255)
    department = models.JSONField(default=list)

    def __str__(self):
        return self.username

    def set_security_key(self, raw_code):
        self.securityKey = make_password(raw_code)

    def check_security_key(self, raw_code):
        return check_password(raw_code, self.securityKey)
    
    def make_random_password(self):
        import random
        import string
        characters = string.ascii_letters + string.digits + string.punctuation
        random_password = ''.join(random.choice(characters) for i in range(12))
        return random_password
  