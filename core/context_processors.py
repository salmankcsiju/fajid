from django.conf import settings
from core.models import ApplicationVersion

def fajid_context(request):
    """
    Context processor to inject application branding, version, and user info into all Django templates.
    """
    current_version_obj = ApplicationVersion.objects.filter(is_current=True).first()
    
    if current_version_obj:
        version_str = current_version_obj.version
        release_name = current_version_obj.release_name
    else:
        version_str = getattr(settings, 'FAJID_VERSION', '1.0.0')
        release_name = getattr(settings, 'FAJID_RELEASE_NAME', 'Initial Release')

    return {
        'FAJID_APP_NAME': getattr(settings, 'FAJID_APP_NAME', 'Fajid'),
        'FAJID_VERSION': version_str,
        'FAJID_RELEASE_NAME': release_name,
        'FAJID_THEME_COLOR': getattr(settings, 'FAJID_THEME_COLOR', '#1e3a8a'),
        'CURRENT_VERSION_OBJ': current_version_obj,
    }
