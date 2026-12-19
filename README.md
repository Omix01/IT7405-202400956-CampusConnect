# CampusConnect — Student Clubs & Events Portal

**IT7405 Web Development with Non-Relational Databases — Individual Project**
Student: Hasan Ebrahim (202400956) · Bahrain Polytechnic

CampusConnect is a Django 5.2 + MongoDB + Bootstrap 5 web application that gives student clubs one place to publish events and gives students one place to discover them and register.

---

## 1. Business problem and functionality

Student clubs at the Polytechnic announce events through posters, group chats and separate forms. Students miss events, organizers cannot see how many places remain, and paper or spreadsheet sign-up sheets cannot manage a waitlist fairly.

CampusConnect implements four business capabilities:

1. **Event discovery and search** — students browse published upcoming events, search by keyword, filter by category, club or start date, and read the full event page with embedded venue information, schedule, tags, fee and live capacity.
2. **Online registration with capacity and waitlist** — a student registers with their name, student ID, email and programme. The system creates or reuses one participant record, confirms the place if capacity allows, or waitlists the registration when the event is full. Every registration gets a unique reference.
3. **Student self-service** — a student can look up all registrations using their student ID (no password needed), view a confirmation page by reference, and cancel a confirmed or waitlisted registration before the event starts. Cancelling a confirmed place promotes the earliest waitlisted student automatically.
4. **Event publishing and lifecycle management** — staff sign in to a dedicated organizer dashboard to create, edit, publish, cancel and delete events, and to manage every registration status (confirmed, waitlisted, cancelled, attended).

The **Django admin** is also enabled for full model administration.

---

## 2. Technology stack

| Layer | Technology |
|---|---|
| Server side | Python 3.12, Django 5.2.19 |
| MongoDB connection | `django-mongodb-backend` 5.2.4 (MongoDB-maintained, replaces Djongo, which is incompatible with Django 5.x) |
| MongoDB driver | PyMongo 4.20.3 |
| Database | MongoDB Community Server 8.x (local `mongodb://127.0.0.1:27017/`, database `campus_events`) |
| Client side | HTML5, CSS3, Bootstrap 5.3.3 (vendored locally under `static/vendor/bootstrap/`, no CDN needed) |
| Templates | Django Template Language with template inheritance |
| Database scripts | MongoDB Shell (`mongosh`) scripts in `database/` |

---

## 3. Project structure

```
02_Project_Code/
├── manage.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── campus_events/                 # Django project package
│   ├── settings.py                # MongoDB settings, apps, templates, static files
│   ├── urls.py                    # /admin/, organizer login/logout, app URLs
│   ├── wsgi.py / asgi.py
│   └── mongo_migrations/          # MongoDB migrations for admin, auth, contenttypes
├── events/                        # Django application
│   ├── models.py                  # Club, Event, Participant, Registration
│   ├── forms.py                   # EventForm, RegistrationForm, OrganizerLoginForm
│   ├── views.py                   # Public pages + staff organizer views
│   ├── urls.py
│   ├── admin.py                   # Django admin registrations
│   ├── migrations/                # events migration (models and indexes)
│   └── management/commands/seed_demo.py
├── templates/                     # base + events + organizer + login templates
│   ├── base.html
│   ├── registration/login.html
│   └── events/*.html
├── static/
│   ├── css/site.css               # theme on top of Bootstrap
│   └── vendor/bootstrap/          # bootstrap.min.css + bootstrap.bundle.min.js (local)
└── database/                      # reproducible MongoDB Shell scripts
    ├── mongo_shell_crud.js        # CRUD demonstration on events_participant
    ├── mongo_shell_explain.js     # indexes + explain("executionStats") for two app queries
    └── README.md
```

---

## 4. Set up and run (from zero)

These steps work on Windows, macOS and Linux. Commands assume you are in the `02_Project_Code` folder.

### 4.1 Install Python and MongoDB

1. Install **Python 3.12** (or 3.11/3.12) from python.org. On Windows, tick “Add python.exe to PATH”.
2. Install **MongoDB Community Server 8.x** from https://www.mongodb.com/try/download/community and install it as a service, **or** run a local container if you already use Docker:
   ```bash
   docker run -d --name campus-mongo -p 27017:27017 mongo:8.0
   ```
   Either way, MongoDB must listen on `127.0.0.1:27017`. No MongoDB Atlas account is needed and no credentials are stored in this repository.

### 4.2 Create and activate the virtual environment

Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4.3 Configure environment (optional)

Default local settings already work:
- `MONGODB_URI=mongodb://127.0.0.1:27017/`
- `MONGODB_DB=campus_events`

To override, set environment variables (see `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `MONGODB_URI`, `MONGODB_DB`. Never commit a real production secret.

### 4.4 Apply migrations and seed demo data

Migrations are included in the repository. With MongoDB running:
```bash
python manage.py migrate
python manage.py seed_demo
```
Expected final migration lines and seed confirmation:
```
Applying events.0001_initial... OK
Seeded 7 clubs, 13 events, 12 participants and 45 registrations into the MongoDB database.
```
(Seed data is fictional and illustrative only. Run `python manage.py seed_demo --reset` to rebuild it from scratch.)

### 4.5 Create an organizer account

```bash
python manage.py createsuperuser
```
Enter any username, email and password you choose. The account is a Django superuser, so it can sign in at both `/organizer/login/` and `/admin/`. Student registration does **not** need an account.

### 4.6 Run the server

```bash
python manage.py runserver
```
Open **http://127.0.0.1:8000/**.

| URL | Purpose |
|---|---|
| `/` | Home page with featured upcoming events |
| `/events/` | Event catalogue with search and filters |
| `/events/<slug>/` | Event details and registration form |
| `/my-registrations/` | Look up registrations by student ID |
| `/registrations/<reference>/` | Registration status page (confirmation, waitlist, cancel) |
| `/clubs/` | Club directory and club event pages |
| `/organizer/` | Staff organizer dashboard (sign in required) |
| `/admin/` | Django admin site (staff account required) |

### 4.7 Quick acceptance test

1. Open `/events/`, search for `mongodb` or choose category `Technology`; the MongoDB Data Modelling Clinic appears.
2. Open an event with places left, register with any student ID; the success page shows a `CE-XXXXXX` reference.
3. Open **Robotics Bootcamp** (capacity 4, already full in the seed). Register with a new student ID: it is waitlisted.
4. Open `/my-registrations/`, enter that student ID, cancel the confirmed registration; the earliest waitlisted student is promoted and a message reports it.
5. Sign in at `/organizer/` as the superuser, create or edit an event, change a registration status, then visit `/admin/` to see the MongoDB documents.

---

## 5. Database design (MongoDB)

Four collections are created by Django migrations (`events_*`):

| Collection | Document fields (examples) | BSON types |
|---|---|---|
| `events_club` | `_id`, `name`, `slug`, `category`, `description`, `email`, `founded_on`, `is_active`, `created_at` | ObjectId, string, date, bool |
| `events_event` | `_id`, `title`, `slug`, `club_id`, `category`, `description`, `starts_at`, `ends_at`, `venue` (embedded object), `tags` (array), `capacity`, `fee`, `status`, `is_featured`, timestamps | ObjectId ref, date, embedded document, array of strings, int, decimal128, bool |
| `events_participant` | `_id`, `full_name`, `student_id`, `email`, `programme`, `created_at` | ObjectId, string, date |
| `events_registration` | `_id`, `event_id`, `participant_id`, `status`, `reference`, `notes`, `registered_at`, `updated_at` | ObjectId refs, string, date |

**Modelling choices**
- **Embedding:** `venue` is embedded inside each event because it is a value object that belongs to one event, is always read with the event and has no independent lifecycle. `tags` is an array of strings embedded in the event.
- **Referencing:** `Event.club_id` references `Club` (many events → one club, one-to-many); `Registration.event_id` references `Event` and `Registration.participant_id` references `Participant`. Registrations are their own collection because they change independently, grow over time and need unique indexing per event/participant.
- **Cardinality:** one Club to many Events (one-to-many); one Participant to many Registrations and one Event to many Registrations (one-to-many); each Registration is one Event + one Participant. No many-to-many embedding is used.
- **Indexes:** `evt_status_cat_date_idx` (`status, category, starts_at`), `evt_club_status_date_idx` (`club_id, status, starts_at`), `reg_evt_status_date_idx` (`event_id, status, registered_at`), `reg_part_status_idx` (`participant_id, status`), plus unique indexes on slugs, student ID, registration reference and `(event_id, participant_id)`.

Two application queries are analysed with `explain("executionStats")` in `database/mongo_shell_explain.js` and in the project report:
1. public catalogue filter: `status=published`, `category=Technology`, `starts_at >= now`, sorted by `starts_at` → uses `evt_status_cat_date_idx`.
2. event attendee list: `event_id=<ObjectId>`, `status=confirmed`, sorted by `registered_at` → uses `reg_evt_status_date_idx`.

---

## 6. Django–MongoDB connectivity and ODM

- `campus_events/settings.py` sets `DATABASES["default"]["ENGINE"] = "django_mongodb_backend"` (MongoDB connection), `NAME = "campus_events"`, `HOST = "mongodb://127.0.0.1:27017/"`.
- `django_mongodb_backend` is Django's MongoDB backend and acts as the object-document mapper. Python model classes map to collections (`events_event`), fields map to BSON fields, `ForeignKey` values are stored as ObjectId references (`club_id`, `event_id`, `participant_id`), `JSONField` stores the embedded `venue` object and the `tags` array, and `ObjectIdAutoField` supplies MongoDB `_id` values.
- Custom app configs (`events/apps.py`) set `default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"` for Django admin/auth/contenttypes; their migrations live under `campus_events/mongo_migrations/`.
- Views follow **Model–View–Template (MVT)**: models define documents; views (`events/views.py`) implement business logic, run ORM queries and prepare context; templates render HTML using the Django Template Language (`{% extends %}`, `{% include %}`, `{% for %}`, filters, `{% url %}`, `{% csrf_token %}`), styled with Bootstrap 5.
- Migrations used: `python manage.py makemigrations admin auth contenttypes`, `python manage.py makemigrations events`, `python manage.py migrate`, `python manage.py showmigrations`.

> Note: `django-mongodb-backend` does not support SQL joins, so the application deliberately queries by stored ObjectId fields (e.g. `filter(event_id=event.id)`) and attaches related objects and registration counts in Python rather than using `select_related`/join filters.

---

## 7. Generative AI acknowledgement

Generative AI tools were used for this assessment and are disclosed in the report's **Acknowledgements** section as required by the project brief (v2.0 instructions 5 and 6): an OpenCode coding agent (DeepSeek V4.1 Flash free model) was used on 19 December 2026 to help design and generate the Django project code, templates, seed data, database scripts, documentation, report draft and demonstration narration. All outputs were reviewed and tested against a running MongoDB instance, and the student must be able to explain and defend the submitted artefacts in the Project Defence.
