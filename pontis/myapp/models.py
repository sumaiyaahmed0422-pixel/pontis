# Create your models here.

from django.contrib.auth.models import User
from django.db import models

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Global resources
    lumber = models.IntegerField(default=0)
    blueprints = models.IntegerField(default=0)
    
    # Daily login / streak
    streak_count = models.IntegerField(default=0)
    last_login_date = models.DateField(null=True, blank=True)
    
    # First-time reward flag
    is_new_user = models.BooleanField(default=True)

    @property
    def get_active_lp(self):
        from .models import UserLanguageProgress  # avoid circular import

        active = UserLanguageProgress.objects.filter(
            user=self.user,
            active=True
        ).first()

        return active.lp if active else 0

    def __str__(self):
        return self.user.username


class UserLanguageProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    language = models.CharField(max_length=50)
    
    # LP is tracked per language
    lp = models.IntegerField(default=0)
    
    # Whether this is the currently active language
    active = models.BooleanField(default=False)
    
    # Track last accessed progress in the platform
    last_accessed_plank = models.CharField(max_length=100, blank=True, null=True)
    last_accessed_nail = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_arch = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_plank = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_joist = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        unique_together = ("user", "language")

    def __str__(self):
        return f"{self.user.username} - {self.language}"