# ISO-only: widen technical_expert column for JSON from checkboxes (no mdr DB field)

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0155_alter_b012form_std_type"),
    ]

    operations = [
        migrations.AlterField(
            model_name="b012form",
            name="technical_expert_with_code",
            field=models.TextField(blank=True, null=True),
        ),
    ]
