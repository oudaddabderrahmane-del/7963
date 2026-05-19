"""
Django Admin integration for bulk data import
Adds CSV/JSON import forms to the Django admin interface
"""
import csv
import json
import io
from datetime import datetime
from django.contrib import admin, messages
from django import forms
from django.shortcuts import render, redirect
from django.urls import path
from django.db import transaction


class ImportCSVForm(forms.Form):
    file = forms.FileField(label="Select CSV/JSON file")
    import_type = forms.ChoiceField(
        choices=[
            ("vehicles", "Vehicles"),
            ("telemetry", "Telemetry Data"),
            ("products", "Products"),
            ("athletes", "Athletes"),
        ],
        label="Import Type",
    )


@admin.action(description="Import data from CSV/JSON file")
def bulk_import_action(modeladmin, request, queryset):
    if "import_file" in request.FILES:
        return handle_import(modeladmin, request, queryset)
    return render(request, "admin/import_form.html", {
        "form": ImportCSVForm(),
        "opts": modeladmin.model._meta,
        "title": "Import Data",
    })


def handle_import(modeladmin, request, queryset):
    form = ImportCSVForm(request.POST, request.FILES)
    if not form.is_valid():
        return render(request, "admin/import_form.html", {
            "form": form,
            "opts": modeladmin.model._meta,
            "title": "Import Data - Error",
        })

    file = request.FILES["file"]
    import_type = form.cleaned_data["import_type"]
    content = file.read().decode("utf-8")
    imported = 0
    errors = []

    try:
        if file.name.endswith(".csv"):
            data = list(csv.DictReader(io.StringIO(content)))
        elif file.name.endswith(".json"):
            raw = json.loads(content)
            data = raw if isinstance(raw, list) else [raw]
        else:
            messages.error(request, "Unsupported file format. Use CSV or JSON.")
            return redirect(request.path)

        with transaction.atomic():
            for i, row in enumerate(data):
                try:
                    result = create_from_import(modeladmin.model, row, import_type)
                    if result:
                        imported += 1
                    else:
                        errors.append(f"Row {i + 1}: Failed to create record")
                except Exception as e:
                    errors.append(f"Row {i + 1}: {str(e)}")

        if imported:
            messages.success(request, f"Successfully imported {imported} records.")

        if errors:
            messages.warning(
                request,
                f"Imported {imported} records with {len(errors)} errors. "
                f"First errors: {'; '.join(errors[:5])}",
            )

    except Exception as e:
        messages.error(request, f"Import failed: {str(e)}")

    return redirect(request.path)


def create_from_import(model_class, row: dict, import_type: str) -> bool:
    """Create a model instance from an import row"""
    if import_type == "vehicles":
        model_class.objects.create(
            name=row.get("name", row.get("Name", "")),
            brand=row.get("brand", row.get("Brand", "")),
            type=row.get("type", row.get("Type", "")),
            year=int(row.get("year", row.get("Year", 2024))),
            category=row.get("category", row.get("Category", "")),
            description=row.get("description", row.get("Description", "")),
            image_url=row.get("image_url", row.get("Image", "")),
            specs=row,
            is_featured=str(row.get("featured", "")).lower() == "true",
        )
    elif import_type == "telemetry":
        model_class.objects.create(
            session_id=int(row.get("session_id", 1)),
            lap_number=int(row.get("lap_number", 1)),
            timestamp=datetime.now(),
            speed=float(row.get("speed", 0) or 0),
            rpm=float(row.get("rpm", 0) or 0),
            gear=int(row.get("gear", 0) or 0),
            throttle=float(row.get("throttle", 0) or 0),
            brake=float(row.get("brake", 0) or 0),
            lateral_g=float(row.get("lateral_g", 0) or 0),
            longitudinal_g=float(row.get("longitudinal_g", 0) or 0),
            metadata=row,
        )
    else:
        model_class.objects.create(**{k: v for k, v in row.items() if v})

    return True


# Mixin to add import functionality to any admin class
class ImportAdminMixin:
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("import/", self.admin_site.admin_view(self.import_view), name="import_data"),
        ]
        return custom_urls + urls

    def import_view(self, request):
        return bulk_import_action(self, request, self.model.objects.none())

    actions = [bulk_import_action]
