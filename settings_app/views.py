from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SiteSettings
from .forms import SiteSettingsForm


@login_required
def settings_view(request):
    if not request.user.is_admin_general:
        messages.error(request, 'Sin permisos.')
        return redirect('dashboard:index')
    obj = SiteSettings.get_settings()
    form = SiteSettingsForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Configuración guardada.')
        return redirect('settings_app:settings')
    return render(request, 'settings_app/settings.html', {'form': form})
