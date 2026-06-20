import decimal

from django.apps import AppConfig
from django.conf import settings


class HomeConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "home"

    def ready(self):
        # SQLite decimal conversion can fail when stored values are not strict floats.
        # Patch the backend converter to fall back to a broader Decimal conversion.
        if settings.DATABASES.get('default', {}).get('ENGINE', '').endswith('sqlite3'):
            from django.db.backends.sqlite3.operations import DatabaseOperations

            original_get_decimalfield_converter = DatabaseOperations.get_decimalfield_converter

            def tolerant_get_decimalfield_converter(self, expression):
                converter = original_get_decimalfield_converter(self, expression)
                if converter is None:
                    return converter

                def wrapped(value, expression, connection):
                    if value is None:
                        return None
                    try:
                        return converter(value, expression, connection)
                    except Exception:
                        try:
                            return decimal.Decimal(value)
                        except Exception:
                            return None

                return wrapped

            DatabaseOperations.get_decimalfield_converter = tolerant_get_decimalfield_converter
