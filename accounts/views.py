from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from .models import User, LoginLog
from .forms import LoginForm, UserCreateForm, UserUpdateForm, PasswordChangeForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        ip = _get_ip(request)

        try:
            user_obj = User.objects.get(email=email)
            if user_obj.is_locked():
                messages.error(request, f'Cuenta bloqueada. Intente más tarde.')
                return render(request, 'accounts/login.html', {'form': form})
        except User.DoesNotExist:
            user_obj = None

        user = authenticate(request, username=email, password=password)
        if user:
            user.failed_login_attempts = 0
            user.locked_until = None
            user.last_login_ip = ip
            user.save(update_fields=['failed_login_attempts', 'locked_until', 'last_login_ip'])
            login(request, user)
            LoginLog.objects.create(user=user, action='login', ip_address=ip, branch=user.branch)
            return redirect('dashboard:index')
        else:
            if user_obj:
                user_obj.failed_login_attempts += 1
                max_attempts = getattr(settings, 'MAX_LOGIN_ATTEMPTS', 5)
                if user_obj.failed_login_attempts >= max_attempts:
                    lockout = getattr(settings, 'LOCKOUT_DURATION', 300)
                    user_obj.locked_until = timezone.now() + timedelta(seconds=lockout)
                    messages.error(request, 'Cuenta bloqueada por múltiples intentos fallidos.')
                user_obj.save(update_fields=['failed_login_attempts', 'locked_until'])
                LoginLog.objects.create(user=user_obj, action='failed', ip_address=ip)
            messages.error(request, 'Credenciales inválidas.')

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    LoginLog.objects.create(user=request.user, action='logout', ip_address=_get_ip(request), branch=request.user.branch)
    logout(request)
    return redirect('accounts:login')


@login_required
def user_list(request):
    if not request.user.is_branch_admin:
        messages.error(request, 'Sin permisos.')
        return redirect('dashboard:index')
    users = User.objects.select_related('branch').all()
    if not request.user.can_see_all_branches and request.user.branch:
        users = users.filter(branch=request.user.branch)
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
def user_create(request):
    if not request.user.is_branch_admin:
        messages.error(request, 'Sin permisos.')
        return redirect('accounts:user_list')
    form = UserCreateForm(request.POST or None, current_user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Usuario creado exitosamente.')
        return redirect('accounts:user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Nuevo Usuario'})


@login_required
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    if not request.user.is_branch_admin:
        messages.error(request, 'Sin permisos.')
        return redirect('accounts:user_list')
    form = UserUpdateForm(request.POST or None, instance=user, current_user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Usuario actualizado.')
        return redirect('accounts:user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Editar Usuario'})


@login_required
def profile(request):
    form = PasswordChangeForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Contraseña actualizada.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


def _get_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0]
    return request.META.get('REMOTE_ADDR')
