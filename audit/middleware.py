from django.utils.deprecation import MiddlewareMixin

class AuditMiddleware(MiddlewareMixin):
    """Lightweight audit middleware - detailed logging done in views."""
    SKIP_PATHS = ['/static/', '/media/', '/admin/jsi18n/']

    def process_request(self, request):
        for path in self.SKIP_PATHS:
            if request.path.startswith(path):
                return None
        return None
