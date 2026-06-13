from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect
from .models import AuditLog
from accounts.models import LoginLog


@login_required
def audit_log(request):
    if not request.user.is_admin_general:
        messages.error(request, 'Sin permisos.')
        return redirect('dashboard:index')
    logs = AuditLog.objects.select_related('user', 'branch')[:500]
    login_logs = LoginLog.objects.select_related('user', 'branch')[:200]
    return render(request, 'audit/audit_log.html', {'logs': logs, 'login_logs': login_logs})
