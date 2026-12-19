from django.contrib import admin

from .models import Club, Event, Participant, Registration


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_active", "founded_on", "email")
    list_filter = ("category", "is_active")
    search_fields = ("name", "description", "email")
    readonly_fields = ("slug", "created_at")
    fields = (
        "name",
        "slug",
        "category",
        "description",
        "email",
        "founded_on",
        "is_active",
        "created_at",
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "club", "category", "starts_at", "status", "capacity", "is_featured")
    list_filter = ("status", "category", "is_featured")
    search_fields = ("title", "description")
    readonly_fields = ("slug", "created_at", "updated_at")
    fieldsets = (
        (
            "Event details",
            {
                "fields": (
                    "title",
                    "slug",
                    "club",
                    "category",
                    "description",
                    "tags",
                    "is_featured",
                )
            },
        ),
        (
            "Schedule and embedded venue",
            {"fields": ("starts_at", "ends_at", "venue")},
        ),
        (
            "Places and status",
            {"fields": ("capacity", "fee", "status", "created_at", "updated_at")},
        ),
    )


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("full_name", "student_id", "email", "programme", "created_at")
    search_fields = ("full_name", "student_id", "email")
    readonly_fields = ("created_at",)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("reference", "event", "participant", "status", "registered_at")
    list_filter = ("status",)
    search_fields = ("reference", "notes")
    readonly_fields = ("reference", "registered_at", "updated_at")
    fields = ("event", "participant", "status", "notes", "reference", "registered_at", "updated_at")
