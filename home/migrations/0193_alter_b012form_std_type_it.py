from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0192_alter_b012form_std_type'),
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
                    ('it', 'IT'),
                ],
                default='iso',
                max_length=50,
            ),
        ),
    ]
