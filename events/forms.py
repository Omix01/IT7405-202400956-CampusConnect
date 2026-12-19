from datetime import datetime, timedelta
from decimal import Decimal

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils import timezone

from .models import CATEGORY_CHOICES, EVENT_STATUS_CHOICES, Event


class BootstrapFormMixin:
    """Applies Bootstrap 5 classes and helpful HTML attributes to widgets."""

    def apply_bootstrap(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("rows", 3)
            if name in ("full_name", "student_id", "email", "programme", "title", "venue_name"):
                widget.attrs.setdefault("autocomplete", "off")


class EventForm(BootstrapFormMixin, forms.ModelForm):
    """Organizer form. Venue is edited as separate inputs and saved as an embedded document."""

    venue_name = forms.CharField(label="Venue name", max_length=120, required=True)
    venue_room = forms.CharField(label="Room / hall", max_length=60, required=False)
    venue_building = forms.CharField(label="Building", max_length=80, required=False)
    venue_address = forms.CharField(label="Campus / address", max_length=160, required=False)
    tags_text = forms.CharField(
        label="Tags",
        required=False,
        help_text="Comma-separated keywords, for example: robotics, workshop, beginners",
    )

    class Meta:
        model = Event
        fields = [
            "title",
            "club",
            "category",
            "description",
            "starts_at",
            "ends_at",
            "venue_name",
            "venue_room",
            "venue_building",
            "venue_address",
            "capacity",
            "fee",
            "tags_text",
            "status",
            "is_featured",
        ]
        labels = {
            "starts_at": "Starts at",
            "ends_at": "Ends at",
            "is_featured": "Feature on the home page",
            "fee": "Fee (BHD)",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "What will happen at the event?"}),
            "starts_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}
            ),
            "ends_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}
            ),
            "capacity": forms.NumberInput(attrs={"min": 1, "max": 500}),
            "fee": forms.NumberInput(attrs={"min": 0, "step": "0.01"}),
            "status": forms.Select(),
            "category": forms.Select(choices=CATEGORY_CHOICES),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["starts_at"].input_formats = [
            "%Y-%m-%dT%H:%M",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M",
        ]
        self.fields["ends_at"].input_formats = self.fields["starts_at"].input_formats
        self.fields["status"].choices = EVENT_STATUS_CHOICES
        self.fields["starts_at"].widget.attrs["class"] = "form-control"
        self.fields["ends_at"].widget.attrs["class"] = "form-control"
        if self.instance and self.instance.pk:
            venue = self.instance.venue or {}
            self.fields["venue_name"].initial = venue.get("name", "")
            self.fields["venue_room"].initial = venue.get("room", "")
            self.fields["venue_building"].initial = venue.get("building", "")
            self.fields["venue_address"].initial = venue.get("address", "")
            self.fields["tags_text"].initial = ", ".join(self.instance.tags or [])
            if self.instance.starts_at:
                self.fields["starts_at"].initial = timezone.localtime(
                    self.instance.starts_at
                ).strftime("%Y-%m-%dT%H:%M")
            if self.instance.ends_at:
                self.fields["ends_at"].initial = timezone.localtime(
                    self.instance.ends_at
                ).strftime("%Y-%m-%dT%H:%M")
        else:
            start = (timezone.localtime() + timedelta(days=14)).replace(
                hour=16, minute=0, second=0, microsecond=0
            )
            end = start + timedelta(hours=2)
            self.fields["starts_at"].initial = start.strftime("%Y-%m-%dT%H:%M")
            self.fields["ends_at"].initial = end.strftime("%Y-%m-%dT%H:%M")
            self.fields["status"].initial = "draft"
            self.fields["category"].initial = "Technology"
        self.apply_bootstrap()
        self.fields["is_featured"].widget.attrs["class"] = "form-check-input"

    def clean_tags_text(self):
        raw = self.cleaned_data.get("tags_text", "") or ""
        tags = []
        for item in raw.split(","):
            tag = " ".join(item.strip().lower().split())
            if tag and tag not in tags:
                tags.append(tag[:24])
        if len(tags) > 8:
            raise forms.ValidationError("Please use at most 8 tags.")
        return tags

    def clean(self):
        cleaned = super().clean()
        starts_at = cleaned.get("starts_at")
        ends_at = cleaned.get("ends_at")
        if starts_at and ends_at:
            if ends_at <= starts_at:
                self.add_error("ends_at", "The end time must be after the start time.")
            elif ends_at - starts_at < timedelta(minutes=30):
                self.add_error("ends_at", "An event must last at least 30 minutes.")
        return cleaned

    def save(self, commit=True):
        event = super().save(commit=False)
        event.venue = {
            "name": (self.cleaned_data.get("venue_name") or "").strip(),
            "room": (self.cleaned_data.get("venue_room") or "").strip(),
            "building": (self.cleaned_data.get("venue_building") or "").strip(),
            "address": (self.cleaned_data.get("venue_address") or "").strip(),
        }
        event.tags = self.cleaned_data.get("tags_text") or []
        if commit:
            event.save()
        return event


class RegistrationForm(BootstrapFormMixin, forms.Form):
    full_name = forms.CharField(label="Full name", max_length=120)
    student_id = forms.CharField(
        label="Student ID",
        max_length=20,
        help_text="Use the ID printed on your student card, e.g. 202400956.",
    )
    email = forms.EmailField(label="Email address")
    programme = forms.CharField(label="Programme", max_length=100, required=False)
    notes = forms.CharField(
        label="Anything the organisers should know? (optional)",
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "maxlength": 300}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["full_name"].widget.attrs["placeholder"] = "e.g. Sara Ahmed"
        self.fields["student_id"].widget.attrs["placeholder"] = "e.g. 202400101"
        self.fields["email"].widget.attrs["placeholder"] = "you@student.polytechnic.bh"
        self.fields["programme"].widget.attrs["placeholder"] = "e.g. BSc Web Development"
        self.apply_bootstrap()

    def clean_full_name(self):
        return " ".join(self.cleaned_data["full_name"].split())

    def clean_student_id(self):
        value = (self.cleaned_data.get("student_id") or "").strip().upper()
        cleaned = "".join(ch for ch in value if ch.isalnum() or ch == "-")
        if len(cleaned) < 5:
            raise forms.ValidationError("Enter a valid student ID (at least 5 letters or digits).")
        if len(cleaned) > 20:
            raise forms.ValidationError("Student ID must be 20 characters or fewer.")
        return cleaned

    def clean_programme(self):
        return " ".join((self.cleaned_data.get("programme") or "").split())

    def clean_notes(self):
        return (self.cleaned_data.get("notes") or "").strip()


class OrganizerLoginForm(AuthenticationForm):
    """Bootstrap-styled login form for the organizer area."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
            field.widget.attrs.setdefault("autocomplete", "current-password")
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Organizer username", "autofocus": True, "autocomplete": "username"}
        )
        self.fields["password"].widget.attrs["placeholder"] = "Password"
