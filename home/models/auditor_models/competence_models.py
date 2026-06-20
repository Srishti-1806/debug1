from django.db import models
from home.models import CustomUser

class AuditorCompetence(models.Model):
    """
    Stores individual competence/certification records for an auditor.
    This is managed by the auditor after their initial application.
    """
    auditor = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='competences')
    heading = models.CharField(max_length=255, verbose_name="Certification/Competence Title")
    content = models.TextField(verbose_name="Details and Remarks")
    date_added = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_updated'] # Show the most recently updated first

    def __str__(self):
        return f"{self.heading} - {self.auditor.username}"