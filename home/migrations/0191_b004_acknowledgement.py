from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0190_b004auditplan_multisite_address"),
    ]

    operations = [
        migrations.CreateModel(
            name="B004Acknowledgement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("recipient_email", models.EmailField(max_length=254)),
                ("recipient_name", models.CharField(blank=True, max_length=255)),
                ("recipient_type", models.CharField(choices=[("client", "Client")], default="client", max_length=20)),
                ("designation", models.CharField(blank=True, max_length=255)),
                ("comments", models.TextField(blank=True)),
                ("cc_emails", models.JSONField(blank=True, default=list)),
                ("acknowledged", models.BooleanField(default=False)),
                ("acknowledged_at", models.DateTimeField(blank=True, null=True)),
                ("acknowledged_by_ip", models.GenericIPAddressField(blank=True, null=True)),
                ("auto_acknowledged", models.BooleanField(default=False)),
                ("auto_ack_due_at", models.DateTimeField(blank=True, null=True)),
                ("mail_sent_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("notification_sent_at", models.DateTimeField(blank=True, null=True)),
                ("notification_result", models.JSONField(blank=True, default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("b004_form", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="acknowledgements", to="home.b004auditplan")),
            ],
            options={
                "verbose_name": "B004 Acknowledgement",
                "verbose_name_plural": "B004 Acknowledgements",
                "ordering": ["recipient_type", "recipient_email"],
                "unique_together": {("b004_form", "recipient_email", "recipient_type")},
            },
        ),
    ]
