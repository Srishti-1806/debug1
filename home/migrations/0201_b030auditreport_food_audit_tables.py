# Generated manually for B030 food scheme audit trail tables.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0200_b030auditreport_company_key_documented_information_reference'),
    ]

    operations = [
        migrations.AddField(
            model_name='b030auditreport',
            name='food_common_clause_audit',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='b030auditreport',
            name='food_iso_22000_clause_audit',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='b030auditreport',
            name='food_haccp_codex_clause_audit',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='b030auditreport',
            name='food_stage2_readiness',
            field=models.JSONField(blank=True, default=list),
        ),
    ]
