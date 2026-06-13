from django.db import models


class SiteSettings(models.Model):
    company_name = models.CharField('Nombre Empresa', max_length=200, default='Mi Óptica')
    legal_name = models.CharField('Razón Social', max_length=200, blank=True)
    ruc = models.CharField('RUC/NIT', max_length=20, blank=True)
    address = models.CharField('Dirección', max_length=300, blank=True)
    phone = models.CharField('Teléfono', max_length=20, blank=True)
    email = models.EmailField('Correo', blank=True)
    website = models.URLField('Sitio web', blank=True)

    logo = models.ImageField('Logo Principal', upload_to='settings/', null=True, blank=True)
    logo_print = models.ImageField('Logo Impresión', upload_to='settings/', null=True, blank=True)
    favicon = models.ImageField('Favicon', upload_to='settings/', null=True, blank=True)
    login_image = models.ImageField('Imagen Login', upload_to='settings/', null=True, blank=True)

    primary_color = models.CharField('Color Primario', max_length=7, default='#2c3e50')
    secondary_color = models.CharField('Color Secundario', max_length=7, default='#3498db')
    accent_color = models.CharField('Color Acento', max_length=7, default='#e74c3c')

    class Meta:
        verbose_name = 'Configuración'

    def __str__(self): return self.company_name

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
