from decimal import Decimal
from datetime import date
from uuid import uuid4

from django.apps import apps
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.db import IntegrityError, transaction
from django.db import models
from django.utils import timezone


class Command(BaseCommand):
    help = "Create additive sample records for the home app models."

    def add_arguments(self, parser):
        parser.add_argument(
            "--tag",
            default="SAMPLE",
            help="Prefix used in generated sample values.",
        )
        parser.add_argument(
            "--per-model",
            type=int,
            default=1,
            help="Number of records to try creating for each model.",
        )
        parser.add_argument(
            "--models",
            nargs="*",
            default=None,
            help="Optional model names or labels to seed, e.g. B004AuditPlan home.B004AuditPlan.",
        )

    def handle(self, *args, **options):
        self.tag = options["tag"].strip() or "SAMPLE"
        self.per_model = max(options["per_model"], 1)
        self.sequence = 0
        self.created = []
        self.skipped = []
        self.errors = []

        requested_models = {item.lower() for item in (options.get("models") or [])}
        models_to_seed = [
            model
            for model in apps.get_app_config("home").get_models()
            if not model._meta.proxy and not model._meta.auto_created
        ]
        if requested_models:
            models_to_seed = [
                model for model in models_to_seed
                if model.__name__.lower() in requested_models
                or model._meta.model_name.lower() in requested_models
                or model._meta.label.lower() in requested_models
            ]

        remaining = []
        for model in models_to_seed:
            for _ in range(self.per_model):
                remaining.append(model)

        for _pass in range(1, 5):
            if not remaining:
                break
            next_remaining = []
            for model in remaining:
                try:
                    obj = self._create_model_instance(model)
                except Exception as exc:
                    next_remaining.append(model)
                    last_error = f"{model._meta.label}: {exc}"
                    if _pass == 4:
                        self.errors.append(last_error)
                else:
                    self.created.append(f"{model._meta.label}#{obj.pk}")
            remaining = next_remaining

        self.stdout.write(self.style.SUCCESS(f"Created {len(self.created)} sample records."))
        if self.created:
            for item in self.created:
                self.stdout.write(f"  + {item}")

        if self.skipped:
            self.stdout.write(self.style.WARNING(f"Skipped {len(self.skipped)} items."))
            for item in self.skipped:
                self.stdout.write(f"  - {item}")

        if self.errors:
            self.stdout.write(self.style.ERROR(f"Could not create {len(self.errors)} records."))
            for item in self.errors:
                self.stdout.write(f"  ! {item}")

    def _create_model_instance(self, model):
        if model._meta.label == "home.CustomUser":
            return self._create_sample_user(model)

        values = {}
        unique_together_fields = {
            field_name
            for group in (model._meta.unique_together or [])
            for field_name in group
        }

        for field in model._meta.fields:
            if field.primary_key or getattr(field, "auto_created", False):
                continue
            if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False):
                continue

            has_default = field.default is not models.NOT_PROVIDED
            required = not field.null and not has_default

            if field.is_relation and field.many_to_one:
                if required or field.name in unique_together_fields:
                    values[field.name] = self._related_instance(
                        field,
                        force_new=field.name in unique_together_fields,
                    )
                continue

            if field.is_relation and field.one_to_one:
                if required:
                    values[field.name] = self._related_instance(field, force_new=True)
                continue

            if not required and has_default:
                continue

            values[field.name] = self._unique_sample_value(model, field)

        with transaction.atomic():
            return model.objects.create(**values)

    def _create_sample_user(self, model):
        username = self._next_unique_text(model, "username", "sample-user", 150).lower()
        email = f"{username}@example.com"
        return model.objects.create_user(
            username=username,
            email=email,
            password="Sample@12345",
            first_name="Sample",
            last_name="User",
            type="Admin",
            phone="9999999999",
        )

    def _related_instance(self, field, force_new=False):
        target = field.remote_field.model
        if isinstance(target, str):
            target = apps.get_model(target)

        if target is ContentType:
            return ContentType.objects.get_for_model(apps.get_model("home", "Leads"))

        if field.one_to_one and not force_new:
            accessor = field.remote_field.get_accessor_name()
            for obj in target.objects.all().order_by("pk")[:50]:
                try:
                    getattr(obj, accessor)
                except target.DoesNotExist:
                    return obj
                except Exception:
                    return obj

        if not force_new:
            existing = target.objects.order_by("pk").first()
            if existing:
                return existing

        return self._create_model_instance(target)

    def _unique_sample_value(self, model, field):
        value = self._sample_value(model, field)
        if not getattr(field, "unique", False):
            return value

        if isinstance(field, (models.CharField, models.TextField, models.EmailField, models.URLField)):
            prefix = self._fit(f"{self.tag}-{model._meta.model_name}-{field.name}", field.max_length)
            return self._next_unique_text(model, field.name, prefix, field.max_length)

        while model.objects.filter(**{field.name: value}).exists():
            value = self._sample_value(model, field)
        return value

    def _next_unique_text(self, model, field_name, prefix, max_length):
        base = str(prefix).strip() or f"{self.tag}-{model._meta.model_name}-{field_name}"
        for _ in range(1000):
            suffix = uuid4().hex[:8]
            if max_length:
                base_limit = max(max_length - len(suffix) - 1, 1)
                candidate = f"{base[:base_limit]}-{suffix}"
            else:
                candidate = f"{base}-{suffix}"
            if not model.objects.filter(**{field_name: candidate}).exists():
                return candidate
        raise IntegrityError(f"Could not generate unique value for {model._meta.label}.{field_name}")

    def _sample_value(self, model, field):
        if field.choices:
            for value, _label in field.choices:
                if value not in ("", None):
                    return value

        if isinstance(field, (models.CharField, models.TextField)):
            if isinstance(field, models.EmailField):
                return self._fit(f"{self._token(model, field.name).lower()}@example.com", field.max_length)
            if isinstance(field, models.URLField):
                return self._fit("https://example.com/sample", field.max_length)
            return self._fit(self._token(model, field.name), field.max_length)

        if isinstance(field, models.UUIDField):
            return uuid4()

        if isinstance(field, models.BooleanField):
            return True

        if isinstance(field, models.DateTimeField):
            return timezone.now()

        if isinstance(field, models.DateField):
            return date.today()

        if isinstance(field, models.TimeField):
            return timezone.now().time().replace(microsecond=0)

        if isinstance(field, models.DecimalField):
            places = field.decimal_places or 0
            return Decimal("1").quantize(Decimal(1).scaleb(-places))

        if isinstance(field, (models.IntegerField, models.PositiveIntegerField, models.BigIntegerField)):
            return 1

        if isinstance(field, models.FloatField):
            return 1.0

        if isinstance(field, models.JSONField):
            return {"sample": True, "tag": self.tag}

        if isinstance(field, (models.FileField, models.ImageField)):
            return "sample/sample-placeholder.txt"

        return self._token(model, field.name)

    def _token(self, model, field_name):
        self.sequence += 1
        return f"{self.tag}-{model._meta.model_name}-{field_name}-{self.sequence}"

    @staticmethod
    def _fit(value, max_length):
        text = str(value)
        if max_length and len(text) > max_length:
            return text[:max_length]
        return text
