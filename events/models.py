from django.db import models
from django.urls import reverse
from django.utils.text import slugify

CATEGORY_CHOICES = [
    ("Technology", "Technology"),
    ("Academic", "Academic"),
    ("Creative Arts", "Creative Arts"),
    ("Business", "Business"),
    ("Sports & Games", "Sports & Games"),
    ("Community", "Community"),
    ("Personal Development", "Personal Development"),
]

EVENT_STATUS_CHOICES = [
    ("draft", "Draft"),
    ("published", "Published"),
    ("cancelled", "Cancelled"),
]

REGISTRATION_STATUS_CHOICES = [
    ("confirmed", "Confirmed"),
    ("waitlisted", "Waitlisted"),
    ("cancelled", "Cancelled"),
    ("attended", "Attended"),
]


class Club(models.Model):
    """A student club that hosts events. Referenced by Event.club."""

    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="Community")
    description = models.TextField()
    email = models.EmailField()
    founded_on = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["is_active", "category"], name="club_active_category_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:80] or "club"
            candidate = base
            suffix = 2
            while Club.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base[:74]}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("events:club_detail", args=[self.slug])


class Event(models.Model):
    """A club event. Venue details are embedded; the club is referenced."""

    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="events")
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="Community")
    description = models.TextField()
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    # Embedded document, e.g. {"name": "...", "room": "...", "building": "...", "address": "..."}
    venue = models.JSONField(default=dict)
    # MongoDB array of strings, e.g. ["robotics", "workshop"]
    tags = models.JSONField(default=list, blank=True)
    capacity = models.PositiveIntegerField(default=30)
    fee = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    status = models.CharField(max_length=12, choices=EVENT_STATUS_CHOICES, default="draft")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["starts_at"]
        indexes = [
            models.Index(fields=["status", "category", "starts_at"], name="evt_status_cat_date_idx"),
            models.Index(fields=["club", "status", "starts_at"], name="evt_club_status_date_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:150] or "event"
            candidate = base
            suffix = 2
            while Event.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base[:144]}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def venue_name(self):
        return (self.venue or {}).get("name", "Venue TBC")

    @property
    def venue_room(self):
        return (self.venue or {}).get("room", "")

    @property
    def venue_building(self):
        return (self.venue or {}).get("building", "")

    @property
    def venue_address(self):
        return (self.venue or {}).get("address", "")

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("events:event_detail", args=[self.slug])


class Participant(models.Model):
    """A student who registers for events."""

    full_name = models.CharField(max_length=120)
    student_id = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    programme = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]
        indexes = [
            models.Index(fields=["student_id"], name="participant_student_id_idx"),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"


class Registration(models.Model):
    """A registration that references one Event and one Participant."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name="registrations")
    status = models.CharField(max_length=12, choices=REGISTRATION_STATUS_CHOICES, default="confirmed")
    reference = models.CharField(max_length=16, unique=True, blank=True, editable=False)
    notes = models.TextField(blank=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-registered_at"]
        constraints = [
            models.UniqueConstraint(fields=["event", "participant"], name="uniq_event_participant"),
        ]
        indexes = [
            models.Index(fields=["event", "status", "registered_at"], name="reg_evt_status_date_idx"),
            models.Index(fields=["participant", "status"], name="reg_part_status_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.reference:
            import secrets

            while True:
                reference = "CE-" + secrets.token_hex(3).upper()
                if not Registration.objects.filter(reference=reference).exists():
                    self.reference = reference
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} - {self.participant_id} @ {self.event_id}"
