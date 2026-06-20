from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0213_b075form_step3_followup_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='b024form',
            name='admin_form_data',
            field=models.JSONField(blank=True, default=dict, help_text='BSCIC staff sections after applicant submit'),
        ),
        migrations.AddField(
            model_name='b024form',
            name='initial_date',
            field=models.DateField(blank=True, help_text='Initial qualification date for final view', null=True),
        ),
    ]
