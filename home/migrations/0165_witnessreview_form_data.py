from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0164_auditorapplication_public_token'),
    ]

    operations = [
        migrations.AddField(
            model_name='witnessreview',
            name='form_data',
            field=models.JSONField(blank=True, default=dict),
        ),
    ]