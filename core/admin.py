from django.contrib import admin
from core.models import ApplicationVersion

@admin.register(ApplicationVersion)
class ApplicationVersionAdmin(admin.ModelAdmin):
    list_display = ('version', 'release_name', 'is_current', 'released_at', 'created_by')
    list_filter = ('is_current', 'released_at')
    search_fields = ('version', 'release_name', 'release_notes')
