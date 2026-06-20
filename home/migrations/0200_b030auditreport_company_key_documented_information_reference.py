# Generated manually for B030 food scheme documented information field.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0199_b030auditreport_applicable_iaf_nace_codes_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='b030auditreport',
            name='company_key_documented_information_reference',
            field=models.TextField(blank=True, null=True),
        ),
    ]
