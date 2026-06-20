from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0187_remove_b004auditplan_client_name_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='b004auditplan',
            name='public_link_token',
            field=models.CharField(blank=True, default=None, max_length=100, null=True, unique=True, verbose_name='Public Link Token'),
        ),
    ]