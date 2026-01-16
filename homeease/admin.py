from django.contrib import admin

# Register your models here.

from .models import Worker

class WorkerAdmin(admin.ModelAdmin):
    list_display = ('get_username', 'get_email', 'contact', 'gender', 'designation', 'experience', 'is_approved')
    list_filter = ('gender', 'designation', 'is_approved')
    search_fields = ('user__username', 'user__email', 'contact', 'designation')

    def get_username(self, obj):
        return obj.user.username
    get_username.admin_order_field = 'user__username'
    get_username.short_description = 'Username'

    def get_email(self, obj):
        return obj.user.email
    get_email.admin_order_field = 'user__email'
    get_email.short_description = 'Email'

admin.site.register(Worker, WorkerAdmin)

from django.contrib import admin
from .models import Service

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'description')
    search_fields = ('name',)
