from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0215_auditlog_consultancylog_source'),
    ]

    operations = [
        migrations.AddField(
            model_name='b024form',
            name='addon_codes_data',
            field=models.JSONField(
                blank=True,
                default=list,
                help_text='Post-qualification addon IAF/NACE/TA/CAT rows with reevaluation date and authorization',
            ),
        ),
    ]
