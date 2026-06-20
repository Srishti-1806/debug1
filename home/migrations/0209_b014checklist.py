# Generated manually for B014 checklist records.

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("home", "0208_b030auditreport_it_scheme_fields"),
    ]

    operations = [
        migrations.CreateModel(
            name="B014Checklist",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("client_name", models.CharField(blank=True, max_length=255, null=True)),
                ("audit_team", models.CharField(blank=True, max_length=255, null=True)),
                ("client_permanent_no", models.CharField(blank=True, max_length=100, null=True)),
                ("audit_report_no", models.CharField(blank=True, max_length=100, null=True)),
                ("audit_cycle", models.CharField(blank=True, choices=[("initial", "Initial (Stage 1 + 2)"), ("surveillance", "Surveillance (1 & 2)"), ("recertification", "Recertification")], max_length=30, null=True)),
                ("applicable_standard", models.CharField(blank=True, choices=[("QMS", "QMS"), ("EMS", "EMS"), ("OHSMS", "OHSMS")], max_length=20, null=True)),
                ("section_statuses", models.JSONField(blank=True, default=dict)),
                ("questionnaire_responses", models.JSONField(blank=True, default=dict)),
                ("extra_notes", models.JSONField(blank=True, default=dict)),
                ("technical_review_responses", models.JSONField(blank=True, default=dict)),
                ("reviewer_decision", models.JSONField(blank=True, default=dict)),
                ("active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("b004_plan", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="b014_checklists", to="home.b004auditplan")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "verbose_name": "B014 Checklist",
                "verbose_name_plural": "B014 Checklists",
                "ordering": ["-created_at"],
            },
        ),
    ]
