from django.apps import AppConfig
from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig

# MongoDB identifiers are BSON ObjectId values, not auto-increment integers.
OBJECT_ID = "django_mongodb_backend.fields.ObjectIdAutoField"


class EventsConfig(AppConfig):
    default_auto_field = OBJECT_ID
    name = "events"


class MongoAdminConfig(AdminConfig):
    default_auto_field = OBJECT_ID


class MongoAuthConfig(AuthConfig):
    default_auto_field = OBJECT_ID


class MongoContentTypesConfig(ContentTypesConfig):
    default_auto_field = OBJECT_ID
