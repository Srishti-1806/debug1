from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0169_b019form_tm2_b019form_tm3_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='auditorapplication',
            name='alternate_email',
            field=models.EmailField(blank=True, max_length=254, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='lead_auditor_certificates',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='public_submission_locked',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterField(
            model_name='auditorapplication',
            name='date_of_birth',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='auditorapplication',
            name='nationality',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AlterField(
            model_name='auditorapplication',
            name='form_schema_version',
            field=models.CharField(blank=True, default='aqaf-v2', max_length=20),
        ),
    ]