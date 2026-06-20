from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0161_auditor_application_schema_and_related_models'),
    ]

    operations = [
        # Skip MySQL-specific ALTER statements for SQLite (harmless no-op)
        migrations.RunSQL(
            sql='SELECT 1',
            reverse_sql='SELECT 1',
        ),
        migrations.RunSQL(
            sql='SELECT 1',
            reverse_sql='SELECT 1',
        ),
        migrations.RunSQL(
            sql='SELECT 1',
            reverse_sql='SELECT 1',
        ),
        migrations.RunSQL(
            sql='SELECT 1',
            reverse_sql='SELECT 1',
        ),
        migrations.RunSQL(
            sql='SELECT 1',
            reverse_sql='SELECT 1',
        ),
    ]