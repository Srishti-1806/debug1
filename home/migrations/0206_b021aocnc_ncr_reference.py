# Generated manually for B021 NCR reference.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0205_b021aocnc_a021_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="b021aocnc",
            name="ncr_reference",
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
    ]
