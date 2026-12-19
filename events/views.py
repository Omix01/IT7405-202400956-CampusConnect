from datetime import datetime, time
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EventForm, RegistrationForm
from .models import (
    CATEGORY_CHOICES,
    Club,
    Event,
    Participant,
    REGISTRATION_STATUS_CHOICES,
    Registration,
)


def staff_required(view_func):
    """Require a signed-in staff user; send guests to the friendly organizer login."""

    @wraps(view_func)
    @login_required(login_url="login")
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Organizer access is limited to staff accounts.")
        return view_func(request, *args, **kwargs)

    return _wrapped


def _club_for(event):
    if not hasattr(event, "_club_cache"):
        event._club_cache = Club.objects.filter(pk=event.club_id).first()
    return event._club_cache


def _decorate_events(events):
    """Attach club, registration counts and capacity fields without SQL joins."""
    for event in events:
        _club_for(event)
        confirmed = Registration.objects.filter(event_id=event.id, status="confirmed").count()
        waitlisted = Registration.objects.filter(event_id=event.id, status="waitlisted").count()
        event.confirmed_count = confirmed
        event.waitlisted_count = waitlisted
        event.spots_left = max(event.capacity - confirmed, 0)
        event.is_full = event.spots_left <= 0
        event.fill_percent = min(100, int((confirmed / event.capacity) * 100)) if event.capacity else 100
    return events


def _reg_status_counts(event):
    confirmed = Registration.objects.filter(event_id=event.id, status="confirmed").count()
    waitlisted = Registration.objects.filter(event_id=event.id, status="waitlisted").count()
    attended = Registration.objects.filter(event_id=event.id, status="attended").count()
    cancelled = Registration.objects.filter(event_id=event.id, status="cancelled").count()
    return confirmed, waitlisted, attended, cancelled


def home(request):
    now = timezone.now()
    upcoming = list(
        Event.objects.filter(status="published", starts_at__gte=now).order_by("starts_at")[:6]
    )
    _decorate_events(upcoming)
    featured = [event for event in upcoming if event.is_featured][:3]
    if not featured:
        featured = upcoming[:3]
    active_clubs = Club.objects.filter(is_active=True).count()
    upcoming_count = Event.objects.filter(status="published", starts_at__gte=now).count()
    registration_count = Registration.objects.exclude(status="cancelled").count()
    context = {
        "featured_events": featured,
        "upcoming_events": upcoming,
        "stats": {
            "upcoming": upcoming_count,
            "clubs": active_clubs,
            "registrations": registration_count,
        },
        "categories": [name for name, _ in CATEGORY_CHOICES],
    }
    return render(request, "events/home.html", context)


def event_list(request):
    now = timezone.now()
    q = (request.GET.get("q") or "").strip()
    category = (request.GET.get("category") or "").strip()
    club_slug = (request.GET.get("club") or "").strip()
    date_from_raw = (request.GET.get("from") or "").strip()

    events_qs = Event.objects.filter(status="published", starts_at__gte=now)
    if q:
        from django.db.models import Q

        events_qs = events_qs.filter(
            Q(title__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q)
        )
    if category:
        events_qs = events_qs.filter(category=category)
    if club_slug:
        club = Club.objects.filter(slug=club_slug).first()
        if club:
            events_qs = events_qs.filter(club_id=club.id)
        else:
            events_qs = events_qs.none()
    date_error = ""
    if date_from_raw:
        try:
            parsed = datetime.strptime(date_from_raw, "%Y-%m-%d")
            start = timezone.make_aware(datetime.combine(parsed.date(), time.min))
            events_qs = events_qs.filter(starts_at__gte=start)
        except ValueError:
            date_error = "The From date was not recognised; showing all dates."

    events = _decorate_events(list(events_qs.order_by("starts_at")[:60]))
    clubs = list(Club.objects.filter(is_active=True).order_by("name"))
    context = {
        "events": events,
        "clubs": clubs,
        "categories": CATEGORY_CHOICES,
        "q": q,
        "selected_category": category,
        "selected_club": club_slug,
        "date_from": date_from_raw,
        "date_error": date_error,
        "result_count": len(events),
    }
    return render(request, "events/event_list.html", context)


def _register_for_event(request, event, form):
    """Validate the form input and create/reuse the participant, then register."""
    if form.is_valid():
        data = form.cleaned_data
        participant = Participant.objects.filter(student_id=data["student_id"]).first()
        if participant is None:
            participant = Participant(
                full_name=data["full_name"],
                student_id=data["student_id"],
                email=data["email"],
                programme=data.get("programme", ""),
            )
            participant.save()
        else:
            changed = False
            if participant.full_name != data["full_name"]:
                participant.full_name = data["full_name"]
                changed = True
            if participant.email != data["email"]:
                participant.email = data["email"]
                changed = True
            if data.get("programme") and participant.programme != data["programme"]:
                participant.programme = data["programme"]
                changed = True
            if changed:
                participant.save()

        existing = Registration.objects.filter(
            event_id=event.id, participant_id=participant.id
        ).first()
        if existing and existing.status != "cancelled":
            form.add_error(
                None,
                f"This student ID is already registered for this event "
                f"(reference {existing.reference}, status: {existing.get_status_display()}).",
            )
            return None

        confirmed = Registration.objects.filter(event_id=event.id, status="confirmed").count()
        new_status = "confirmed" if confirmed < event.capacity else "waitlisted"
        try:
            if existing:
                existing.status = new_status
                existing.notes = data.get("notes", "")
                existing.save()
                registration = existing
            else:
                registration = Registration(
                    event_id=event.id,
                    participant_id=participant.id,
                    status=new_status,
                    notes=data.get("notes", ""),
                )
                registration.save()
        except IntegrityError:
            form.add_error(None, "This student ID is already registered for this event.")
            return None
        if new_status == "confirmed":
            messages.success(
                request,
                f"Registration confirmed for {event.title}. Your reference is {registration.reference}.",
            )
        else:
            messages.warning(
                request,
                f"The event is full, so you have been placed on the waitlist. "
                f"Your reference is {registration.reference}.",
            )
        return registration
    return None


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if event.status != "published" and not request.user.is_staff:
        raise Http404("Event not found")
    _decorate_events([event])
    club = event._club_cache
    now = timezone.now()
    is_past = event.starts_at <= now
    can_register = event.status == "published" and not is_past
    form = None
    if can_register:
        form = RegistrationForm(request.POST or None)
        if request.method == "POST":
            registration = _register_for_event(request, event, form)
            if registration is not None:
                return redirect("events:registration_detail", reference=registration.reference)
    elif request.method == "POST":
        messages.error(request, "Registration is not available for this event.")

    confirmed, waitlisted, attended, cancelled = _reg_status_counts(event)
    context = {
        "event": event,
        "club": club,
        "form": form,
        "can_register": can_register,
        "is_past": is_past,
        "waitlist_count": waitlisted,
        "confirmed_count": confirmed,
    }
    return render(request, "events/event_detail.html", context)


def registration_detail(request, reference):
    registration = get_object_or_404(Registration, reference=reference)
    event = Event.objects.filter(pk=registration.event_id).first()
    participant = Participant.objects.filter(pk=registration.participant_id).first()
    if event is None or participant is None:
        raise Http404("Registration not found")
    now = timezone.now()
    can_cancel = (
        registration.status in ("confirmed", "waitlisted")
        and event.status == "published"
        and event.starts_at > now
    )
    _decorate_events([event])
    context = {
        "registration": registration,
        "event": event,
        "participant": participant,
        "club": event._club_cache,
        "can_cancel": can_cancel,
    }
    return render(request, "events/registration_detail.html", context)


def _promote_waitlist(event):
    """Move the earliest waitlisted registration to confirmed when a place opens."""
    confirmed = Registration.objects.filter(event_id=event.id, status="confirmed").count()
    if confirmed >= event.capacity:
        return None
    next_waiting = (
        Registration.objects.filter(event_id=event.id, status="waitlisted")
        .order_by("registered_at")
        .first()
    )
    if next_waiting:
        next_waiting.status = "confirmed"
        next_waiting.save()
        return next_waiting
    return None


@require_POST
def cancel_registration(request, reference):
    registration = get_object_or_404(Registration, reference=reference)
    event = Event.objects.filter(pk=registration.event_id).first()
    if event is None:
        raise Http404("Event not found")
    now = timezone.now()
    if registration.status not in ("confirmed", "waitlisted"):
        messages.info(request, "This registration is already cancelled or attended.")
    elif event.status != "published" or event.starts_at <= now:
        messages.error(request, "This event has already started or is not open for changes.")
    else:
        was_confirmed = registration.status == "confirmed"
        registration.status = "cancelled"
        registration.save()
        messages.success(request, f"Registration {registration.reference} was cancelled.")
        if was_confirmed:
            promoted = _promote_waitlist(event)
            if promoted:
                messages.info(
                    request,
                    f"Place released: the earliest waitlisted registration ({promoted.reference}) was promoted.",
                )
    return redirect("events:registration_detail", reference=registration.reference)


def my_registrations(request):
    student_id_raw = (request.GET.get("student_id") or "").strip()
    participant = None
    registrations = []
    if student_id_raw:
        student_id = "".join(ch for ch in student_id_raw.upper() if ch.isalnum() or ch == "-")
        participant = Participant.objects.filter(student_id__iexact=student_id).first()
        if participant:
            registrations = list(
                Registration.objects.filter(participant_id=participant.id).order_by("-registered_at")
            )
            for reg in registrations:
                reg.event_obj = Event.objects.filter(pk=reg.event_id).first()
    context = {
        "student_id": student_id_raw,
        "participant": participant,
        "registrations": registrations,
        "searched": bool(student_id_raw),
    }
    return render(request, "events/my_registrations.html", context)


def club_list(request):
    clubs = list(Club.objects.filter(is_active=True).order_by("name"))
    now = timezone.now()
    for club in clubs:
        club.upcoming_count = Event.objects.filter(
            club_id=club.id, status="published", starts_at__gte=now
        ).count()
    return render(request, "events/club_list.html", {"clubs": clubs})


def club_detail(request, slug):
    club = get_object_or_404(Club, slug=slug)
    now = timezone.now()
    events = list(
        Event.objects.filter(club_id=club.id, status="published", starts_at__gte=now).order_by(
            "starts_at"
        )
    )
    _decorate_events(events)
    past_events = list(
        Event.objects.filter(club_id=club.id, status="published", starts_at__lt=now)
        .order_by("-starts_at")[:4]
    )
    return render(
        request,
        "events/club_detail.html",
        {"club": club, "events": events, "past_events": past_events},
    )


# ---------------------------------------------------------------------------
# Organizer area (staff only)
# ---------------------------------------------------------------------------


@staff_required
def manage_dashboard(request):
    now = timezone.now()
    events = list(Event.objects.all().order_by("-starts_at"))
    counts = {
        "total": len(events),
        "published": Event.objects.filter(status="published").count(),
        "draft": Event.objects.filter(status="draft").count(),
        "cancelled": Event.objects.filter(status="cancelled").count(),
        "upcoming": Event.objects.filter(status="published", starts_at__gte=now).count(),
        "clubs": Club.objects.count(),
        "registrations": Registration.objects.count(),
        "confirmed": Registration.objects.filter(status="confirmed").count(),
        "waitlisted": Registration.objects.filter(status="waitlisted").count(),
        "cancelled_regs": Registration.objects.filter(status="cancelled").count(),
        "attended": Registration.objects.filter(status="attended").count(),
    }
    recent = list(Registration.objects.all().order_by("-registered_at")[:6])
    for reg in recent:
        reg.event_obj = Event.objects.filter(pk=reg.event_id).first()
        reg.participant_obj = Participant.objects.filter(pk=reg.participant_id).first()
    upcoming = _decorate_events(
        list(Event.objects.filter(status="published", starts_at__gte=now).order_by("starts_at")[:5])
    )
    return render(
        request,
        "events/manage_dashboard.html",
        {"counts": counts, "recent_registrations": recent, "upcoming_events": upcoming},
    )


@staff_required
def manage_event_list(request):
    events = _decorate_events(list(Event.objects.all().order_by("-starts_at")))
    return render(request, "events/manage_event_list.html", {"events": events})


@staff_required
def manage_event_create(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save()
        messages.success(request, f"Event \u201c{event.title}\u201d was created with status {event.get_status_display()}.")
        return redirect("events:manage_event_list")
    return render(
        request,
        "events/manage_event_form.html",
        {"form": form, "mode": "Create", "heading": "Create a new event"},
    )


@staff_required
def manage_event_edit(request, slug):
    event = get_object_or_404(Event, slug=slug)
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        event = form.save()
        messages.success(request, f"Event \u201c{event.title}\u201d was updated.")
        return redirect("events:manage_event_list")
    return render(
        request,
        "events/manage_event_form.html",
        {"form": form, "event": event, "mode": "Edit", "heading": "Edit event"},
    )


@staff_required
@require_POST
def manage_event_delete(request, slug):
    event = get_object_or_404(Event, slug=slug)
    title = event.title
    event.delete()
    messages.success(request, f"Event \u201c{title}\u201d and its registrations were deleted.")
    return redirect("events:manage_event_list")


@staff_required
def manage_event_registrations(request, slug):
    event = get_object_or_404(Event, slug=slug)
    _decorate_events([event])
    registrations = list(Registration.objects.filter(event_id=event.id).order_by("registered_at"))
    for reg in registrations:
        reg.participant_obj = Participant.objects.filter(pk=reg.participant_id).first()
    confirmed, waitlisted, attended, cancelled = _reg_status_counts(event)
    context = {
        "event": event,
        "club": event._club_cache,
        "registrations": registrations,
        "counts": {
            "confirmed": confirmed,
            "waitlisted": waitlisted,
            "attended": attended,
            "cancelled": cancelled,
        },
        "status_choices": REGISTRATION_STATUS_CHOICES,
    }
    return render(request, "events/manage_event_registrations.html", context)


@staff_required
@require_POST
def manage_registration_status(request, reference):
    registration = get_object_or_404(Registration, reference=reference)
    event = Event.objects.filter(pk=registration.event_id).first()
    if event is None:
        raise Http404("Event not found")
    allowed = {choice for choice, _ in REGISTRATION_STATUS_CHOICES}
    new_status = (request.POST.get("status") or "").strip()
    if new_status not in allowed:
        messages.error(request, "Unknown registration status.")
        return redirect("events:manage_event_registrations", slug=event.slug)
    if new_status == registration.status:
        messages.info(request, f"Registration {registration.reference} is already {registration.get_status_display().lower()}.")
        return redirect("events:manage_event_registrations", slug=event.slug)
    old_status = registration.status
    if new_status == "confirmed" and old_status != "confirmed":
        confirmed = Registration.objects.filter(event_id=event.id, status="confirmed").count()
        if confirmed >= event.capacity:
            messages.error(
                request,
                f"\u201c{event.title}\u201d is already at capacity ({event.capacity} confirmed). "
                "Cancel a confirmed place or leave this registration on the waitlist.",
            )
            return redirect("events:manage_event_registrations", slug=event.slug)
    registration.status = new_status
    registration.save()
    messages.success(
        request,
        f"Registration {registration.reference} changed from {old_status} to {new_status}.",
    )
    if old_status == "confirmed" and new_status in ("cancelled", "waitlisted"):
        promoted = _promote_waitlist(event)
        if promoted:
            messages.info(
                request,
                f"The earliest waitlisted registration ({promoted.reference}) was promoted to confirmed.",
            )
    return redirect("events:manage_event_registrations", slug=event.slug)
