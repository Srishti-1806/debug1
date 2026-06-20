from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("home", "0162_restore_step1_application_fks"),
    ]

    operations = [
        # migrations.AddField(
        #     model_name='applicationdocument',
        #     name='uploaded_at',
        #     field=models.DateTimeField(default=django.utils.timezone.now),
        # ),
    ]
