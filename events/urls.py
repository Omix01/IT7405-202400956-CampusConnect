from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.home, name="home"),
    path("events/", views.event_list, name="event_list"),
    path("events/<slug:slug>/", views.event_detail, name="event_detail"),
    path(
        "registrations/<str:reference>/",
        views.registration_detail,
        name="registration_detail",
    ),
    path(
        "registrations/<str:reference>/cancel/",
        views.cancel_registration,
        name="cancel_registration",
    ),
    path("my-registrations/", views.my_registrations, name="my_registrations"),
    path("clubs/", views.club_list, name="club_list"),
    path("clubs/<slug:slug>/", views.club_detail, name="club_detail"),
    # Organizer area
    path("organizer/", views.manage_dashboard, name="manage_dashboard"),
    path("organizer/events/", views.manage_event_list, name="manage_event_list"),
    path("organizer/events/new/", views.manage_event_create, name="manage_event_create"),
    path("organizer/events/<slug:slug>/edit/", views.manage_event_edit, name="manage_event_edit"),
    path(
        "organizer/events/<slug:slug>/delete/",
        views.manage_event_delete,
        name="manage_event_delete",
    ),
    path(
        "organizer/events/<slug:slug>/registrations/",
        views.manage_event_registrations,
        name="manage_event_registrations",
    ),
    path(
        "organizer/registrations/<str:reference>/status/",
        views.manage_registration_status,
        name="manage_registration_status",
    ),
]
