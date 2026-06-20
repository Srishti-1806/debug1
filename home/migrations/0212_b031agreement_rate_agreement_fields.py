from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0211_b031agreement_applicant_signed_cdr_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='b031agreement',
            name='applicant_signed_rate_agreement',
            field=models.FileField(blank=True, null=True, upload_to='auditor_documents/agreements/applicant_signed/'),
        ),
        migrations.AddField(
            model_name='b031agreement',
            name='final_rate_agreement',
            field=models.FileField(blank=True, null=True, upload_to='auditor_documents/agreements/final/'),
        ),
        migrations.AddField(
            model_name='b031agreement',
            name='original_rate_agreement',
            field=models.FileField(blank=True, null=True, upload_to='auditor_documents/agreements/original/'),
        ),
    ]
