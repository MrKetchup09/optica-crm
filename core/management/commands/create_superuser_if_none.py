from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Create default superuser if no users exist'

    def handle(self, *args, **options):
        if not User.objects.exists():
            User.objects.create_superuser(
                email='admin@optica.com',
                password='Admin1234!',
                first_name='Super',
                last_name='Admin'
            )
            self.stdout.write(self.style.SUCCESS(
                'Superusuario creado: admin@optica.com / Admin1234!\n'
                'IMPORTANTE: Cambia la contraseña en el primer acceso.'
            ))
        else:
            self.stdout.write('Ya existen usuarios.')
