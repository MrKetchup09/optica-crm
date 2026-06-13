from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email requerido')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', User.SUPER_ADMIN)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    SUPER_ADMIN = 'super_admin'
    ADMIN_GENERAL = 'admin_general'
    ADMIN_BRANCH = 'admin_branch'
    OPTOMETRIST = 'optometrist'
    SELLER = 'seller'
    RECEPTIONIST = 'receptionist'

    ROLE_CHOICES = [
        (SUPER_ADMIN, 'Super Administrador'),
        (ADMIN_GENERAL, 'Administrador General'),
        (ADMIN_BRANCH, 'Administrador de Sucursal'),
        (OPTOMETRIST, 'Optometrista'),
        (SELLER, 'Vendedor'),
        (RECEPTIONIST, 'Recepción'),
    ]

    email = models.EmailField(unique=True)
    first_name = models.CharField('Nombre', max_length=100)
    last_name = models.CharField('Apellido', max_length=100)
    role = models.CharField('Rol', max_length=30, choices=ROLE_CHOICES, default=SELLER)
    branch = models.ForeignKey(
        'branches.Branch', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='users', verbose_name='Sucursal'
    )
    phone = models.CharField('Teléfono', max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    objects = UserManager()

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f'{self.get_full_name()} ({self.get_role_display()})'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def is_locked(self):
        if self.locked_until and timezone.now() < self.locked_until:
            return True
        return False

    @property
    def is_super_admin(self): return self.role == self.SUPER_ADMIN
    @property
    def is_admin_general(self): return self.role in [self.SUPER_ADMIN, self.ADMIN_GENERAL]
    @property
    def is_branch_admin(self): return self.role in [self.SUPER_ADMIN, self.ADMIN_GENERAL, self.ADMIN_BRANCH]
    @property
    def can_see_all_branches(self): return self.role in [self.SUPER_ADMIN, self.ADMIN_GENERAL]


class LoginLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_logs')
    action = models.CharField(max_length=20)  # login, logout, failed
    ip_address = models.GenericIPAddressField(null=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    branch = models.ForeignKey('branches.Branch', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Log de Acceso'
