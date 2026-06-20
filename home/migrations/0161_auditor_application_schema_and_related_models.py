from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0160_alter_b019form_accreditation_alter_b019form_arn_no_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='auditorapplication',
            name='address',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='applying_roles',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='computer_skill',
            field=models.CharField(blank=True, max_length=50, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='declaration_confirmed',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='enrollment_status',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='form_schema_version',
            field=models.CharField(blank=True, default='aqaf-v1', max_length=20),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='gender',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='language_skills',
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='other_relevant_experience',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='total_experience',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='prefix',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='signature_date',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='signature_file',
            field=models.FileField(blank=True, null=True, upload_to='auditor_documents/signatures/'),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='standards_applying_for',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='auditorapplication',
            name='technical_file_review',
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.CreateModel(
            name='ApplicationDocument',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('document_type', models.CharField(choices=[('qualification_certificates', 'Qualification Certificates / Records'), ('previous_experience_records', 'Previous Experience Certificates / Records'), ('training_certificates', 'Training Certificates'), ('audit_log_documents', 'Audit Log (For Auditor)'), ('consultancy_log_documents', 'Consultancy Log(s)'), ('training_log_documents', 'Training Log (Delivered training by you)'), ('medical_insurance_documents', 'Medical Insurance / Self Declaration'), ('identity_documents', 'National ID Proof / Passport'), ('technical_file_documents', 'Technical Files / Design Dossiers Log')], max_length=100)),
                ('file', models.FileField(upload_to='auditor_documents/application_enclosures/')),
                ('uploaded_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('application', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='application_documents', to='home.auditorapplication')),
            ],
        ),
        migrations.CreateModel(
            name='AuditExperience',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('standard', models.CharField(blank=True, max_length=255, null=True)),
                ('no_of_audits_done', models.IntegerField(blank=True, default=0)),
                ('remarks', models.TextField(blank=True, null=True)),
                ('application', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='audit_experiences', to='home.auditorapplication')),
            ],
        ),
        migrations.CreateModel(
            name='EducationDetail',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('qualification_level', models.CharField(max_length=255)),
                ('year_of_completion', models.CharField(blank=True, max_length=50, null=True)),
                ('duration', models.CharField(blank=True, max_length=100, null=True)),
                ('relevant_subjects', models.CharField(blank=True, max_length=255, null=True)),
                ('college_university_institute', models.CharField(blank=True, max_length=255, null=True)),
                ('application', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='education_details', to='home.auditorapplication')),
            ],
        ),
        migrations.CreateModel(
            name='LeadAuditorRegistration',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(blank=True, max_length=255, null=True)),
                ('standard', models.CharField(blank=True, max_length=255, null=True)),
                ('reg_body', models.CharField(blank=True, max_length=255, null=True)),
                ('certificate_no', models.CharField(blank=True, max_length=255, null=True)),
                ('issue_date', models.DateField(blank=True, null=True)),
                ('industry_sector_approved', models.TextField(blank=True, null=True)),
                ('application', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='lead_auditor_registration', to='home.auditorapplication')),
            ],
        ),
        migrations.CreateModel(
            name='TrainingRecord',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('s_no', models.IntegerField(blank=True, null=True)),
                ('event_publication_name', models.CharField(blank=True, max_length=255, null=True)),
                ('topics', models.CharField(blank=True, max_length=255, null=True)),
                ('date', models.DateField(blank=True, null=True)),
                ('duration', models.CharField(blank=True, max_length=100, null=True)),
                ('application', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='training_records', to='home.auditorapplication')),
            ],
        ),
        migrations.CreateModel(
            name='WorkExperience',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('period', models.CharField(blank=True, max_length=255, null=True)),
                ('company_location', models.CharField(blank=True, max_length=255, null=True)),
                ('business_activity', models.TextField(blank=True, null=True)),
                ('department_designation_duties', models.TextField(blank=True, null=True)),
                ('application', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='work_experiences', to='home.auditorapplication')),
            ],
        ),
    ]
