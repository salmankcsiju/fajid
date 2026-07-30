from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class ApplicationVersion(models.Model):
    version = models.CharField(max_length=20, unique=True, help_text="e.g. 1.0.0")
    release_name = models.CharField(max_length=100, default="Release")
    release_notes = models.TextField(blank=True, default="")
    is_current = models.BooleanField(default=False)
    released_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-released_at', '-id']
        verbose_name = 'Application Version'
        verbose_name_plural = 'Application Versions'

    def save(self, *args, **kwargs):
        if self.is_current:
            # Set all other versions to is_current=False
            ApplicationVersion.objects.filter(is_current=True).exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"v{self.version} - {self.release_name} {'(Current)' if self.is_current else ''}"
