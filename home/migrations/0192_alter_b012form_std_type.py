from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0191_b004_acknowledgement'),
    ]

    operations = [
        migrations.AlterField(
            model_name='b012form',
            name='std_type',
            field=models.CharField(
                choices=[
                    ('iso', 'ISO'),
                    ('mdr', 'MDR'),
                    ('food', 'Food Scheme'),
                ],
                default='iso',
                max_length=50,
            ),
        ),
    ]
