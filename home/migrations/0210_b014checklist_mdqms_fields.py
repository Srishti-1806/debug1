from django.db import migrations, models


def add_checklist_type_if_missing(apps, schema_editor):
    B014Checklist = apps.get_model("home", "B014Checklist")
    table_name = B014Checklist._meta.db_table
    existing_columns = {
        column.name
        for column in schema_editor.connection.introspection.get_table_description(
            schema_editor.connection.cursor(),
            table_name,
        )
    }
    if "checklist_type" in existing_columns:
        return

    field = models.CharField(
        choices=[
            ("standard", "Standard"),
            ("mdqms", "MDQMS"),
        ],
        default="standard",
        max_length=20,
    )
    field.set_attributes_from_name("checklist_type")
    schema_editor.add_field(B014Checklist, field)


def remove_checklist_type_if_present(apps, schema_editor):
    B014Checklist = apps.get_model("home", "B014Checklist")
    table_name = B014Checklist._meta.db_table
    existing_columns = {
        column.name
        for column in schema_editor.connection.introspection.get_table_description(
            schema_editor.connection.cursor(),
            table_name,
        )
    }
    if "checklist_type" not in existing_columns:
        return

    field = models.CharField(max_length=20, default="standard")
    field.set_attributes_from_name("checklist_type")
    schema_editor.remove_field(B014Checklist, field)


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0209_b014checklist"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    add_checklist_type_if_missing,
                    remove_checklist_type_if_present,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="b014checklist",
                    name="checklist_type",
                    field=models.CharField(
                        choices=[
                            ("standard", "Standard"),
                            ("mdqms", "MDQMS"),
                        ],
                        default="standard",
                        max_length=20,
                    ),
                ),
            ],
        ),
        migrations.AlterField(
            model_name="b014checklist",
            name="audit_cycle",
            field=models.CharField(
                blank=True,
                choices=[
                    ("initial", "Initial (Stage 1 + 2)"),
                    ("surveillance", "Surveillance (1 & 2)"),
                    ("recertification", "Recertification"),
                    ("Stage-1", "Stage-1"),
                    ("Stage-2", "Stage-2"),
                    ("SA", "SA"),
                    ("REA", "REA"),
                    ("SPA", "SPA"),
                ],
                max_length=30,
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name="b014checklist",
            name="applicable_standard",
            field=models.CharField(
                blank=True,
                choices=[
                    ("QMS", "QMS"),
                    ("EMS", "EMS"),
                    ("OHSMS", "OHSMS"),
                    ("MDQMS", "MDQMS"),
                ],
                max_length=20,
                null=True,
            ),
        ),
    ]
