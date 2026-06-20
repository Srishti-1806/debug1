from django.db import migrations, models
import uuid


def populate_public_tokens(apps, schema_editor):
    AuditorApplication = apps.get_model('home', 'AuditorApplication')
    for application in AuditorApplication.objects.filter(public_token__isnull=True):
        application.public_token = uuid.uuid4()
        application.save(update_fields=['public_token'])


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0163_applicationdocument_uploaded_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='auditorapplication',
            name='public_token',
            field=models.UUIDField(blank=True, db_index=True, editable=False, null=True, unique=True),
        ),
        migrations.RunPython(populate_public_tokens, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='auditorapplication',
            name='public_token',
            field=models.UUIDField(db_index=True, default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
