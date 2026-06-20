# Generated migration for B012 team fields reorganization

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0183_b019_acknowledgement_system'),
    ]

    operations = [
        # Add verbose_name to existing team leader field
        migrations.AlterField(
            model_name='b012form',
            name='review_at_ho_by_name',
            field=models.CharField(
                blank=True,
                max_length=255,
                null=True,
                verbose_name='Team Leader'
            ),
        ),
        
        # Add verbose_name to existing team members field
        migrations.AlterField(
            model_name='b012form',
            name='independent_verification_by_quality',
            field=models.CharField(
                blank=True,
                max_length=255,
                null=True,
                verbose_name='Team Members (Single)'
            ),
        ),
        
        # Add new team_members field
        migrations.AddField(
            model_name='b012form',
            name='team_members',
            field=models.TextField(
                blank=True,
                help_text='Names of team members who will participate in the audit',
                null=True,
                verbose_name='Team Members (multiple, comma-separated)'
            ),
        ),
        
        # Add new technical_expert field (links to technical_expert_with_code)
        migrations.AddField(
            model_name='b012form',
            name='technical_expert',
            field=models.CharField(
                blank=True,
                help_text='Technical Expert name with code/ID',
                max_length=255,
                null=True,
                verbose_name='Technical Expert'
            ),
        ),
        
        # Add new observer field (replaces auditors_internal_external for clarity)
        migrations.AddField(
            model_name='b012form',
            name='observer',
            field=models.CharField(
                blank=True,
                help_text='Observer name and role (if any)',
                max_length=255,
                null=True,
                verbose_name='Observer'
            ),
        ),
    ]
