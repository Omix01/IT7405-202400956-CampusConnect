"""Populate the campus_events MongoDB database with realistic, clearly fictional demo data.

Run:  python manage.py seed_demo
      python manage.py seed_demo --reset
"""
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Club, Event, Participant, Registration


CLUBS = [
    {
        "name": "Robotics Club",
        "category": "Technology",
        "description": (
            "A hands-on community for students who build sensors, microcontrollers and small robots. "
            "Weekly build nights prepare teams for inter-campus exhibitions."
        ),
        "email": "robotics@campus-clubs.example",
        "founded_on": date(2024, 9, 15),
    },
    {
        "name": "Computing Society",
        "category": "Technology",
        "description": (
            "Student-led workshops on programming, databases and web development. The society runs "
            "peer code reviews and practical lab sessions in the computing hub."
        ),
        "email": "computing@campus-clubs.example",
        "founded_on": date(2024, 10, 2),
    },
    {
        "name": "Chess Club",
        "category": "Sports & Games",
        "description": (
            "Casual and competitive chess for every level, from lunchtime blitz to the annual rapid "
            "championship."
        ),
        "email": "chess@campus-clubs.example",
        "founded_on": date(2025, 2, 10),
    },
    {
        "name": "Debate Society",
        "category": "Academic",
        "description": (
            "Practice public speaking, structured argument and presentation skills in a supportive "
            "weekly forum."
        ),
        "email": "debate@campus-clubs.example",
        "founded_on": date(2024, 11, 6),
    },
    {
        "name": "Photography Club",
        "category": "Creative Arts",
        "description": (
            "Photo walks, portfolio reviews and exhibitions for student photographers, whether you "
            "shoot on a phone or a camera."
        ),
        "email": "photography@campus-clubs.example",
        "founded_on": date(2025, 1, 20),
    },
    {
        "name": "Entrepreneurship Hub",
        "category": "Business",
        "description": (
            "Students exploring startup ideas through pitch clinics, mentoring and the end-of-year "
            "innovation showcase."
        ),
        "email": "entrepreneurship@campus-clubs.example",
        "founded_on": date(2024, 9, 28),
    },
    {
        "name": "Volunteering Network",
        "category": "Community",
        "description": (
            "Coordinates community service projects and sustainability activities across the campus "
            "and Bahrain."
        ),
        "email": "volunteering@campus-clubs.example",
        "founded_on": date(2024, 10, 12),
    },
]

PARTICIPANTS = [
    ("Sara Ahmed", "202400101", "sara.ahmed@students.example", "BSc Web Development"),
    ("Ali Hassan", "202400102", "ali.hassan@students.example", "BSc Information Systems"),
    ("Fatima Khan", "202400103", "fatima.khan@students.example", "BSc Web Development"),
    ("Omar Yusuf", "202400104", "omar.yusuf@students.example", "BEng Mechatronics"),
    ("Maryam Ali", "202400105", "maryam.ali@students.example", "BSc Information Systems"),
    ("Zainab Karim", "202400106", "zainab.karim@students.example", "BSc Web Development"),
    ("Yousef Ibrahim", "202400107", "yousef.ibrahim@students.example", "BSc Business Informatics"),
    ("Noora Salman", "202400108", "noora.salman@students.example", "BSc Information Systems"),
    ("Hassan Jassim", "202400109", "hassan.jassim@students.example", "BSc Web Development"),
    ("Aisha Rahman", "202400110", "aisha.rahman@students.example", "BSc Business Informatics"),
    ("Mohammed Tariq", "202400111", "mohammed.tariq@students.example", "BEng Mechatronics"),
    ("Layla Hameed", "202400112", "layla.hameed@students.example", "BSc Web Development"),
]


def _aware(year, month, day, hour, minute=0):
    return timezone.make_aware(datetime(year, month, day, hour, minute))


def _venue(name, room, building, address="Isa Town Campus, Bahrain"):
    return {"name": name, "room": room, "building": building, "address": address}


class Command(BaseCommand):
    help = "Seed the MongoDB database with fictional clubs, events, participants and registrations."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing events, clubs, participants and registrations first.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            deleted = 0
            for model in (Registration, Event, Participant, Club):
                count = model.objects.count()
                model.objects.all().delete()
                deleted += count
            self.stdout.write(self.style.WARNING(f"Reset complete: removed {deleted} existing documents."))

        if Event.objects.exists() or Club.objects.exists():
            self.stdout.write(
                self.style.WARNING(
                    "Database already contains events or clubs. Use --reset if you want a clean seed."
                )
            )
            return

        clubs = {}
        for data in CLUBS:
            club = Club.objects.create(**data)
            clubs[club.name] = club

        events_spec = [
            {
                "title": "Robotics Bootcamp: Build Your First Line Follower",
                "club": "Robotics Club",
                "category": "Technology",
                "description": (
                    "A practical two-hour bootcamp where teams assemble a small line-following robot, "
                    "wire sensors and test their first control loop. All components are provided; no "
                    "previous robotics experience is needed. Places are deliberately limited so every "
                    "team gets a workbench and a mentor."
                ),
                "starts_at": _aware(2027, 2, 10, 16, 0),
                "ends_at": _aware(2027, 2, 10, 18, 0),
                "venue": _venue("Student Hub Auditorium", "Hall A", "Building 12"),
                "tags": ["robotics", "arduino", "beginners", "workshop"],
                "capacity": 4,
                "fee": Decimal("5.00"),
                "status": "published",
                "is_featured": True,
            },
            {
                "title": "Campus Chess Rapid Championship",
                "club": "Chess Club",
                "category": "Sports & Games",
                "description": (
                    "Six rounds of rapid chess (10+5) under Swiss pairing. Open to all students; "
                    "boards, clocks and refreshments are supplied. Certificates for the top three "
                    "finishers and best first-year player."
                ),
                "starts_at": _aware(2027, 2, 18, 17, 0),
                "ends_at": _aware(2027, 2, 18, 21, 0),
                "venue": _venue("Student Commons", "Games Room", "Building 8"),
                "tags": ["chess", "tournament", "rapid"],
                "capacity": 24,
                "fee": Decimal("2.00"),
                "status": "published",
                "is_featured": True,
            },
            {
                "title": "Public Speaking Lab: Pitch with Confidence",
                "club": "Debate Society",
                "category": "Academic",
                "description": (
                    "An interactive lab on structure, voice and body language. Participants deliver "
                    "a two-minute pitch and receive constructive feedback from the society's coaches. "
                    "Bring a topic you care about."
                ),
                "starts_at": _aware(2027, 2, 24, 15, 30),
                "ends_at": _aware(2027, 2, 24, 17, 30),
                "venue": _venue("Lecture Theatre 3", "LT3", "Building 6"),
                "tags": ["speaking", "feedback", "confidence"],
                "capacity": 20,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "Street Photography Walk: Isa Town",
                "club": "Photography Club",
                "category": "Creative Arts",
                "description": (
                    "A guided photo walk near campus focusing on composition, light and storytelling. "
                    "Any camera, including a phone, is welcome. We finish with a quick review over "
                    "coffee at the student cafe."
                ),
                "starts_at": _aware(2027, 3, 5, 9, 0),
                "ends_at": _aware(2027, 3, 5, 11, 30),
                "venue": _venue("Meet at Student Hub entrance", "North Gate", "Building 12", "Isa Town, Bahrain"),
                "tags": ["photography", "walk", "composition"],
                "capacity": 15,
                "fee": Decimal("1.50"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "Startup Pitch Clinic",
                "club": "Entrepreneurship Hub",
                "category": "Business",
                "description": (
                    "Bring an early-stage idea and work with mentors to sharpen the problem, value "
                    "proposition and pitch deck. Teams leave with a one-page feedback sheet and next "
                    "steps for the Innovation Showcase."
                ),
                "starts_at": _aware(2027, 3, 12, 14, 0),
                "ends_at": _aware(2027, 3, 12, 17, 0),
                "venue": _venue("Innovation Lab", "Room 204", "Building 14"),
                "tags": ["startup", "pitching", "mentoring"],
                "capacity": 30,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": True,
            },
            {
                "title": "Beach Clean-Up & Sustainability Talk",
                "club": "Volunteering Network",
                "category": "Community",
                "description": (
                    "Join a morning clean-up at a local beach followed by a short talk on waste "
                    "reduction and campus recycling. Gloves, bags and transport from campus are "
                    "provided. Volunteer hours are recorded."
                ),
                "starts_at": _aware(2027, 3, 20, 8, 0),
                "ends_at": _aware(2027, 3, 20, 11, 0),
                "venue": _venue("Meet at Campus Bus Bay", "Bus Bay", "Main Gate"),
                "tags": ["volunteering", "sustainability", "outdoor"],
                "capacity": 40,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "MongoDB Data Modelling Clinic",
                "club": "Computing Society",
                "category": "Technology",
                "description": (
                    "A practical clinic on document modelling: when to embed versus reference, how "
                    "indexes shape query plans, and how to read explain(\"executionStats\"). Bring a "
                    "laptop and a dataset idea."
                ),
                "starts_at": _aware(2027, 3, 27, 13, 0),
                "ends_at": _aware(2027, 3, 27, 15, 0),
                "venue": _venue("Computer Lab 2", "Lab 2", "Building 10"),
                "tags": ["mongodb", "database", "indexes"],
                "capacity": 25,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "Django Web Lab: From Model to Template",
                "club": "Computing Society",
                "category": "Technology",
                "description": (
                    "Follow one feature through a Django project: define a model, create a view, "
                    "render a template and connect a MongoDB-backed form. A good warm-up before "
                    "building the individual project."
                ),
                "starts_at": _aware(2027, 4, 2, 16, 0),
                "ends_at": _aware(2027, 4, 2, 18, 0),
                "venue": _venue("Computer Lab 2", "Lab 2", "Building 10"),
                "tags": ["django", "templates", "web"],
                "capacity": 22,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "Photography Portfolio Review",
                "club": "Photography Club",
                "category": "Creative Arts",
                "description": (
                    "Bring six to eight photographs and receive friendly, structured feedback from "
                    "peers and club mentors. Learn how to sequence an edit and write captions that "
                    "support your images."
                ),
                "starts_at": _aware(2027, 4, 9, 16, 30),
                "ends_at": _aware(2027, 4, 9, 18, 30),
                "venue": _venue("Media Studio", "Studio B", "Building 9"),
                "tags": ["photography", "portfolio", "feedback"],
                "capacity": 12,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
            {
                "title": "Innovation Showcase 2027",
                "club": "Entrepreneurship Hub",
                "category": "Business",
                "description": (
                    "Student teams present prototypes and business ideas to peers, mentors and local "
                    "guests at an open showcase. Registration is for visitors and supporters; teams "
                    "register separately through the Hub."
                ),
                "starts_at": _aware(2027, 4, 16, 10, 0),
                "ends_at": _aware(2027, 4, 16, 14, 0),
                "venue": _venue("Main Auditorium", "Auditorium", "Building 1"),
                "tags": ["innovation", "showcase", "startup"],
                "capacity": 60,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": True,
            },
            {
                "title": "Robotics Open Lab (planning)",
                "club": "Robotics Club",
                "category": "Technology",
                "description": (
                    "An informal open lab session for teams preparing for the next project milestone. "
                    "This draft is visible to organizers only until the room booking is confirmed."
                ),
                "starts_at": _aware(2027, 4, 23, 15, 0),
                "ends_at": _aware(2027, 4, 23, 17, 0),
                "venue": _venue("Makerspace", "Lab 4", "Building 14"),
                "tags": ["robotics", "open lab"],
                "capacity": 18,
                "fee": Decimal("0.00"),
                "status": "draft",
                "is_featured": False,
            },
            {
                "title": "Outdoor Chess Tournament",
                "club": "Chess Club",
                "category": "Sports & Games",
                "description": (
                    "This outdoor edition was cancelled because of the campus grounds maintenance "
                    "schedule. Registered participants were informed and offered a place at the "
                    "indoor rapid championship."
                ),
                "starts_at": _aware(2027, 2, 28, 16, 0),
                "ends_at": _aware(2027, 2, 28, 19, 0),
                "venue": _venue("Campus Garden", "Courtyard", "Building 8"),
                "tags": ["chess", "outdoor"],
                "capacity": 16,
                "fee": Decimal("0.00"),
                "status": "cancelled",
                "is_featured": False,
            },
            {
                "title": "Semester Welcome Social",
                "club": "Volunteering Network",
                "category": "Community",
                "description": (
                    "A relaxed welcome evening for new and returning volunteers with ice-breakers, "
                    "project updates and a sign-up desk for the spring activities."
                ),
                "starts_at": _aware(2026, 11, 20, 17, 0),
                "ends_at": _aware(2026, 11, 20, 19, 0),
                "venue": _venue("Student Hub Auditorium", "Hall B", "Building 12"),
                "tags": ["social", "volunteering"],
                "capacity": 50,
                "fee": Decimal("0.00"),
                "status": "published",
                "is_featured": False,
            },
        ]

        events = {}
        for spec in events_spec:
            event = Event.objects.create(club=clubs[spec["club"]], **{k: v for k, v in spec.items() if k != "club"})
            events[event.title] = event

        participants = []
        for full_name, student_id, email, programme in PARTICIPANTS:
            participants.append(
                Participant.objects.create(
                    full_name=full_name,
                    student_id=student_id,
                    email=email,
                    programme=programme,
                )
            )
        by_name = {p.full_name: p for p in participants}

        registrations = [
            # Robotics Bootcamp (capacity 4): four confirmed + two waitlisted
            ("Robotics Bootcamp: Build Your First Line Follower", "Sara Ahmed", "confirmed", ""),
            ("Robotics Bootcamp: Build Your First Line Follower", "Ali Hassan", "confirmed", ""),
            ("Robotics Bootcamp: Build Your First Line Follower", "Fatima Khan", "confirmed", "First robotics session"),
            ("Robotics Bootcamp: Build Your First Line Follower", "Omar Yusuf", "confirmed", ""),
            ("Robotics Bootcamp: Build Your First Line Follower", "Maryam Ali", "waitlisted", "Happy to take a cancelled place"),
            ("Robotics Bootcamp: Build Your First Line Follower", "Zainab Karim", "waitlisted", ""),
            # Chess Rapid Championship
            ("Campus Chess Rapid Championship", "Hassan Jassim", "confirmed", ""),
            ("Campus Chess Rapid Championship", "Mohammed Tariq", "confirmed", ""),
            ("Campus Chess Rapid Championship", "Noora Salman", "confirmed", ""),
            ("Campus Chess Rapid Championship", "Yousef Ibrahim", "confirmed", ""),
            ("Campus Chess Rapid Championship", "Aisha Rahman", "cancelled", "Clash with lab session"),
            # Public Speaking Lab
            ("Public Speaking Lab: Pitch with Confidence", "Layla Hameed", "confirmed", ""),
            ("Public Speaking Lab: Pitch with Confidence", "Sara Ahmed", "confirmed", ""),
            ("Public Speaking Lab: Pitch with Confidence", "Omar Yusuf", "confirmed", ""),
            # Street Photography Walk
            ("Street Photography Walk: Isa Town", "Fatima Khan", "confirmed", ""),
            ("Street Photography Walk: Isa Town", "Maryam Ali", "confirmed", ""),
            ("Street Photography Walk: Isa Town", "Layla Hameed", "confirmed", ""),
            ("Street Photography Walk: Isa Town", "Noora Salman", "confirmed", ""),
            # Startup Pitch Clinic
            ("Startup Pitch Clinic", "Yousef Ibrahim", "confirmed", ""),
            ("Startup Pitch Clinic", "Aisha Rahman", "confirmed", ""),
            ("Startup Pitch Clinic", "Zainab Karim", "confirmed", "Early-stage campus delivery idea"),
            ("Startup Pitch Clinic", "Hassan Jassim", "confirmed", ""),
            ("Startup Pitch Clinic", "Sara Ahmed", "confirmed", ""),
            # Beach Clean-Up
            ("Beach Clean-Up & Sustainability Talk", "Ali Hassan", "confirmed", ""),
            ("Beach Clean-Up & Sustainability Talk", "Fatima Khan", "confirmed", ""),
            ("Beach Clean-Up & Sustainability Talk", "Mohammed Tariq", "confirmed", ""),
            ("Beach Clean-Up & Sustainability Talk", "Layla Hameed", "confirmed", ""),
            # MongoDB clinic
            ("MongoDB Data Modelling Clinic", "Hassan Jassim", "confirmed", ""),
            ("MongoDB Data Modelling Clinic", "Sara Ahmed", "confirmed", ""),
            ("MongoDB Data Modelling Clinic", "Maryam Ali", "confirmed", ""),
            # Django lab
            ("Django Web Lab: From Model to Template", "Ali Hassan", "confirmed", ""),
            ("Django Web Lab: From Model to Template", "Zainab Karim", "confirmed", ""),
            ("Django Web Lab: From Model to Template", "Hassan Jassim", "confirmed", ""),
            # Photography portfolio review
            ("Photography Portfolio Review", "Fatima Khan", "confirmed", ""),
            ("Photography Portfolio Review", "Noora Salman", "confirmed", ""),
            # Innovation showcase
            ("Innovation Showcase 2027", "Aisha Rahman", "confirmed", ""),
            ("Innovation Showcase 2027", "Yousef Ibrahim", "confirmed", ""),
            ("Innovation Showcase 2027", "Layla Hameed", "confirmed", ""),
            ("Innovation Showcase 2027", "Omar Yusuf", "confirmed", ""),
            ("Innovation Showcase 2027", "Mohammed Tariq", "confirmed", ""),
            # Past welcome social: attended records
            ("Semester Welcome Social", "Sara Ahmed", "attended", ""),
            ("Semester Welcome Social", "Ali Hassan", "attended", ""),
            ("Semester Welcome Social", "Fatima Khan", "attended", ""),
            # Cancelled outdoor chess (no active places)
            ("Outdoor Chess Tournament", "Hassan Jassim", "cancelled", "Event cancelled by organizer"),
            ("Outdoor Chess Tournament", "Noora Salman", "cancelled", "Event cancelled by organizer"),
        ]

        created = 0
        for idx, (event_title, participant_name, status, notes) in enumerate(registrations, start=1):
            event = events[event_title]
            participant = by_name[participant_name]
            Registration.objects.create(
                event_id=event.id,
                participant_id=participant.id,
                status=status,
                notes=notes,
                reference=f"CE-D{idx:04d}",
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(clubs)} clubs, {len(events)} events, {len(participants)} participants "
                f"and {created} registrations into the MongoDB database."
            )
        )
