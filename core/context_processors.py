from django.conf import settings


def app_defaults(request):
    return {
        "APP_DISPLAY_NAME": settings.APP_DISPLAY_NAME,
    }
