from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0214_b024form_admin_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='auditlog',
            name='source',
            field=models.CharField(
                choices=[('STEP1', 'Step 1 Application'), ('POST_ACCOUNT', 'Post-Account (Auditor Profile)')],
                default='STEP1',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='consultancylog',
            name='source',
            field=models.CharField(
                choices=[('STEP1', 'Step 1 Application'), ('POST_ACCOUNT', 'Post-Account (Auditor Profile)')],
                default='STEP1',
                max_length=20,
            ),
        ),
    ]
