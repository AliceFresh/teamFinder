from django.contrib import admin
from users.models import User, Skill


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'name', 'surname', 'is_staff', 'created_at']
    list_filter = ['is_staff', 'is_active']
    search_fields = ['email', 'name', 'surname']


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']