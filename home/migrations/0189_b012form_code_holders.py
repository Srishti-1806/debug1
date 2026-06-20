from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0188_b004auditplan_public_link_token"),
    ]

    operations = [
        migrations.AddField(
            model_name="b012form",
            name="code_holders",
            field=models.TextField(
                blank=True,
                help_text="Team leader/team members marked as code holders",
                null=True,
                verbose_name="Code Holders",
            ),
        ),
    ]
