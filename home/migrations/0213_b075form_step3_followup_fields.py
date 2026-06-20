from django.db import migrations, models


def copy_reviewer_email_to_slot_one(apps, schema_editor):
    B075Form = apps.get_model('home', 'B075Form')
    for form in B075Form.objects.exclude(reviewer_email__isnull=True).exclude(reviewer_email=''):
        if not form.reviewer_email_1:
            form.reviewer_email_1 = form.reviewer_email
            form.save(update_fields=['reviewer_email_1'])


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0212_b031agreement_rate_agreement_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='b075form',
            name='b079_template',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='b075form',
            name='link_sent_date',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_1_comments',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_1_status',
            field=models.CharField(
                choices=[('PENDING', 'Pending'), ('ACCEPTED', 'Accepted'), ('REJECTED', 'Rejected')],
                default='PENDING',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_2_comments',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_2_status',
            field=models.CharField(
                choices=[('PENDING', 'Pending'), ('ACCEPTED', 'Accepted'), ('REJECTED', 'Rejected')],
                default='PENDING',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_email_1',
            field=models.EmailField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='b075form',
            name='reviewer_email_2',
            field=models.EmailField(blank=True, null=True),
        ),
        migrations.RunPython(copy_reviewer_email_to_slot_one, migrations.RunPython.noop),
    ]
