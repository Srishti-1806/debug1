# Generated manually for B030 stage choices.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0201_b030auditreport_food_audit_tables"),
    ]

    operations = [
        migrations.AlterField(
            model_name="b030auditreport",
            name="report_variant",
            field=models.CharField(
                blank=True,
                choices=[
                    ("stage_1", "Stage 1"),
                    ("stage_2", "Stage 2"),
                    ("qeo", "QEO / Stage 2 / Surveillance / Recertification"),
                ],
                max_length=30,
                null=True,
            ),
        ),
    ]
