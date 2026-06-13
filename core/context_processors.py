from settings_app.models import SiteSettings

def site_settings(request):
    try:
        settings = SiteSettings.get_settings()
    except Exception:
        settings = None
    return {'site_settings': settings}

def user_branch(request):
    if request.user.is_authenticated:
        return {'current_branch': getattr(request, 'current_branch', request.user.branch)}
    return {'current_branch': None}
