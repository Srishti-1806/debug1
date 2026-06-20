from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0195_alter_b012form_std_type_mdqms'),
    ]

    operations = [
        migrations.AlterField(
            model_name='b012form',
            name='std_type',
            field=models.CharField(
                choices=[
                    ('iso', 'ISO'),
                    ('mdqms', 'MDQMS (ISO 13485)'),
                    ('mdr', 'MDR'),
                    ('food', 'Food Scheme'),
                    ('it_schemes', 'IT schemes'),
                    ('it', 'IT - BCMS'),
                    ('it_isms', 'IT - ISMS'),
                    ('it_pims', 'IT-PIMS'),
                ],
                default='iso',
                max_length=50,
            ),
        ),
    ]
