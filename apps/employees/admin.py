from django.contrib import admin

from .models import Employee


#admin.site = MyAdminSite(name='myadmin')
admin.site.register(Employee)

admin.site.site_header = "Sistema RH"
admin.site.site_title = "Portal Administrativo RH"
admin.site.index_title = "Bem-vindo ao Sistema RH"

