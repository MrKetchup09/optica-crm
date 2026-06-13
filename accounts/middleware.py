from django.utils import timezone
from django.shortcuts import redirect
from django.contrib import messages


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated and request.method in ['POST', 'PUT', 'DELETE']:
            try:
                from audit.models import AuditLog
                AuditLog.objects.create(
                    user=request.user,
                    action=request.method,
                    path=request.path,
                    ip_address=self._get_ip(request),
                    branch=getattr(request.user, 'branch', None),
                )
            except Exception:
                pass
        return response

    def _get_ip(self, request):
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded:
            return x_forwarded.split(',')[0]
        return request.META.get('REMOTE_ADDR')


class LoginAttemptMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)


class BranchMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.current_branch = request.user.branch
        return self.get_response(request)
