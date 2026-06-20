from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0210_b014checklist_mdqms_fields"),
    ]

    operations = [
        migrations.AlterField(
            model_name="b014checklist",
            name="applicable_standard",
            field=models.CharField(
                blank=True,
                choices=[
                    ("QMS", "QMS"),
                    ("EMS", "EMS"),
                    ("OHSMS", "OHSMS"),
                    ("MDQMS", "MDQMS"),
                    ("ISO22000", "ISO 22000:2018"),
                    ("HACCP", "HACCP"),
                ],
                max_length=20,
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name="b014checklist",
            name="checklist_type",
            field=models.CharField(
                choices=[
                    ("standard", "Standard"),
                    ("mdqms", "MDQMS"),
                    ("iso22000", "ISO 22000:2018"),
                    ("haccp", "HACCP"),
                ],
                default="standard",
                max_length=20,
            ),
        ),
    ]
