# Generated manually for B030 food scheme specific audit table.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0202_alter_b030auditreport_report_variant"),
    ]

    operations = [
        migrations.AddField(
            model_name="b030auditreport",
            name="food_specific_audit",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
