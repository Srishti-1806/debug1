# Generated manually for B030 stage 2 declaration confirmations.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0203_b030auditreport_food_specific_audit"),
    ]

    operations = [
        migrations.AddField(
            model_name="b030auditreport",
            name="non_conflict_confirmation",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="b030auditreport",
            name="audit_report_acceptance_confirmation",
            field=models.BooleanField(default=False),
        ),
    ]
