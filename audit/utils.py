import logging
from .models import AuditLog

logger = logging.getLogger('audit')

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

def log_action(request, action, obj=None, changes=None, notes=''):
    try:
        user = request.user if request.user.is_authenticated else None
        branch = getattr(request, 'current_branch', None)
        if user and not branch:
            branch = getattr(user, 'branch', None)
        AuditLog.objects.create(
            user=user,
            branch=branch,
            action=action,
            model_name=obj.__class__.__name__ if obj else '',
            object_id=str(obj.pk) if obj else '',
            object_repr=str(obj) if obj else '',
            changes=changes,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            url=request.path,
            notes=notes,
        )
    except Exception as e:
        logger.error(f"Error creating audit log: {e}")
