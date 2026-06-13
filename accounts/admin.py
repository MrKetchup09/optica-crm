from django.contrib import admin
from .models import User, LoginLog

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'get_full_name', 'role', 'branch', 'is_active']
    list_filter = ['role', 'is_active', 'branch']
    search_fields = ['email', 'first_name', 'last_name']

@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'ip_address', 'timestamp']
    list_filter = ['action']
    readonly_fields = ['user', 'action', 'ip_address', 'timestamp']
