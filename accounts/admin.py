from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin configuration for CustomUser."""

    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'phone_number', 'passport_number', 'is_staff', 'is_active', 'created_at'
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'nationality')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'passport_number', 'phone_number')
    ordering = ('-created_at',)

    fieldsets = UserAdmin.fieldsets + (
        ('Personal Information', {
            'fields': ('phone_number', 'date_of_birth', 'nationality', 'profile_picture')
        }),
        ('Travel Documents', {
            'fields': ('passport_number',)
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Personal Information', {
            'fields': ('email', 'first_name', 'last_name', 'phone_number',
                       'date_of_birth', 'passport_number', 'nationality')
        }),
    )
