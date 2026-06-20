# Generated manually for B021 AOC/NC records.

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0203_b030auditreport_food_specific_audit"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="B021AocNc",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("client_name", models.CharField(blank=True, max_length=255, null=True)),
                ("cpn", models.CharField(blank=True, max_length=100, null=True)),
                ("arn", models.CharField(blank=True, max_length=100, null=True)),
                ("audit_date", models.DateField(blank=True, null=True)),
                ("standard", models.CharField(blank=True, max_length=255, null=True)),
                ("auditor", models.CharField(blank=True, max_length=255, null=True)),
                (
                    "finding_type",
                    models.CharField(
                        choices=[("AOC", "Area of Concern"), ("NC", "Non-Conformity"), ("OBS", "Observation")],
                        default="AOC",
                        max_length=10,
                    ),
                ),
                (
                    "nc_category",
                    models.CharField(
                        blank=True,
                        choices=[("", "Not applicable"), ("Major", "Major"), ("Minor", "Minor")],
                        max_length=20,
                        null=True,
                    ),
                ),
                ("clause_reference", models.CharField(blank=True, max_length=255, null=True)),
                ("finding_details", models.TextField(blank=True, null=True)),
                ("objective_evidence", models.TextField(blank=True, null=True)),
                ("correction", models.TextField(blank=True, null=True)),
                ("root_cause", models.TextField(blank=True, null=True)),
                ("corrective_action", models.TextField(blank=True, null=True)),
                ("responsible_person", models.CharField(blank=True, max_length=255, null=True)),
                ("target_closure_date", models.DateField(blank=True, null=True)),
                (
                    "closure_status",
                    models.CharField(
                        choices=[("Open", "Open"), ("Submitted", "Submitted"), ("Closed", "Closed")],
                        default="Open",
                        max_length=20,
                    ),
                ),
                ("closure_remarks", models.TextField(blank=True, null=True)),
                ("closed_date", models.DateField(blank=True, null=True)),
                ("active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "b004_plan",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="b021_aoc_nc_records",
                        to="home.b004auditplan",
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "verbose_name": "B021 AOC/NC",
                "verbose_name_plural": "B021 AOC/NC",
                "ordering": ["-created_at"],
            },
        ),
    ]
