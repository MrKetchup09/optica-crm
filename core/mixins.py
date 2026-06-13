from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

class RoleRequiredMixin(LoginRequiredMixin):
    allowed_roles = []
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.allowed_roles and request.user.role not in self.allowed_roles:
            raise PermissionDenied("No tienes permiso para esta sección.")
        return super().dispatch(request, *args, **kwargs)

class BranchFilterMixin:
    branch_field = 'branch'
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in ['super_admin', 'general_admin']:
            return qs
        return qs.filter(**{self.branch_field: user.branch})

class AuditMixin:
    def form_valid(self, form):
        response = super().form_valid(form)
        from audit.utils import log_action
        log_action(self.request, 'UPDATE' if form.instance.pk else 'CREATE', self.object)
        return response
