# Generated manually for A021/B021 non-conformity form fields.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0204_b021aocnc"),
    ]

    operations = [
        migrations.AddField(
            model_name="b021aocnc",
            name="auditee",
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="auditee_dated",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="audit_cycle",
            field=models.CharField(blank=True, max_length=30, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="corrective_action_status",
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="date_due",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="department",
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="originator_approval",
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="originator_approval_date",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="proposed_corrective_action_status",
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="rejection_reason",
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="requirement",
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="team_leader",
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="team_leader_approval",
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="b021aocnc",
            name="team_leader_approval_date",
            field=models.DateField(blank=True, null=True),
        ),
    ]
