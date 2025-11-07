import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hrm_app.settings')
try:
    django.setup()
    from django.utils import translation
    from django.conf import settings
    print('translation.get_language():', translation.get_language())
    print('settings.LANGUAGE_CODE:', settings.LANGUAGE_CODE)
    print('Available LANGUAGES:', settings.LANGUAGES)
except Exception as e:
    print('ERROR:', e)
    import traceback
    traceback.print_exc()
