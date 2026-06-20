from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0196_alter_b012form_std_type_it_schemes'),
    ]

    operations = [
        migrations.AddField(
            model_name='b012form',
            name='mdr_ec_certificate_1',
            field=models.FileField(blank=True, null=True, upload_to='b012/mdr/ec_certificates/'),
        ),
        migrations.AddField(
            model_name='b012form',
            name='mdr_ec_certificate_2',
            field=models.FileField(blank=True, null=True, upload_to='b012/mdr/ec_certificates/'),
        ),
    ]
