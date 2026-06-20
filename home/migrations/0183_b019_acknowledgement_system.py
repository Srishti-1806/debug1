# Generated migration for B019 Acknowledgement System

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0182_alter_auditorapplication_auditor_user_account'),
    ]

    operations = [
        migrations.AddField(
            model_name='b019form',
            name='public_link_token',
            field=models.CharField(blank=True, default=None, max_length=100, null=True, unique=True, verbose_name='Public Link Token'),
        ),
        migrations.AddField(
            model_name='b019form',
            name='mail_sent_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='b019form',
            name='mail_sent_to',
            field=models.JSONField(blank=True, default=dict, help_text='Track who mail was sent to'),
        ),
        migrations.AddField(
            model_name='b019form',
            name='team_members',
            field=models.TextField(blank=True, help_text='Names of team members who will participate in the audit', null=True, verbose_name='Team Members (multiple, comma-separated)'),
        ),
        migrations.AddField(
            model_name='b019form',
            name='technical_expert',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='Technical Expert'),
        ),
        migrations.AddField(
            model_name='b019form',
            name='observer',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='Observer'),
        ),
        migrations.CreateModel(
            name='B019EnclosedDocument',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('file', models.FileField(upload_to='b019_enclosed_documents/%Y/%m/%d/')),
                ('file_name', models.CharField(blank=True, max_length=255)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('b019_form', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='enclosed_documents', to='home.b019form')),
                ('uploaded_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='b019_documents_uploaded', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'B019 Enclosed Document',
                'verbose_name_plural': 'B019 Enclosed Documents',
                'ordering': ['-uploaded_at'],
            },
        ),
        migrations.CreateModel(
            name='B019Acknowledgement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('recipient_email', models.EmailField(max_length=254)),
                ('recipient_name', models.CharField(blank=True, max_length=255)),
                ('recipient_type', models.CharField(choices=[('client', 'Client'), ('team_leader', 'Team Leader'), ('team_member', 'Team Member'), ('technical_expert', 'Technical Expert'), ('observer', 'Observer')], max_length=20)),
                ('acknowledged', models.BooleanField(default=False)),
                ('acknowledged_at', models.DateTimeField(blank=True, null=True)),
                ('acknowledged_by_ip', models.GenericIPAddressField(blank=True, null=True)),
                ('mail_sent_at', models.DateTimeField(auto_now_add=True)),
                ('b019_form', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='acknowledgements', to='home.b019form')),
            ],
            options={
                'verbose_name': 'B019 Acknowledgement',
                'verbose_name_plural': 'B019 Acknowledgements',
                'ordering': ['recipient_type', 'recipient_email'],
            },
        ),
        migrations.AddConstraint(
            model_name='b019acknowledgement',
            constraint=models.UniqueConstraint(fields=('b019_form', 'recipient_email', 'recipient_type'), name='unique_b019_acknowledgement'),
        ),
    ]
