from django.contrib.auth.models import User
from django.db import models
from django.core.exceptions import ValidationError

from django.db.models.signals import post_save
from django.dispatch import receiver

import random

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
    

class Language(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title
    

class Module(models.Model):
    title = models.CharField(max_length=100)
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name="modules")
    order = models.PositiveIntegerField()

    class Meta:
        unique_together = ("language", "order")
        ordering = ["order"]

    def __str__(self):
        return self.title
    

class Lesson(models.Model):
    title = models.CharField(max_length=100)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    order = models.PositiveIntegerField()

    class Meta:
        unique_together = ("module", "order")
        ordering = ["order"]

    def __str__(self):
        return self.title
    

class Flashcard(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="flashcards")
    order = models.PositiveIntegerField()

    front = models.TextField()
    back = models.TextField()

    explanation = models.TextField(blank=True)

    audio = models.FileField(upload_to="flashcard_audio/", blank=True, null=True)

    class Meta:
        ordering = ["order"]
        unique_together = ("lesson", "order")

    def __str__(self):
        return f"{self.lesson} - Card {self.order}"
    
    @staticmethod
    def capitalize_first(text):
        return text[0].upper() + text[1:] if text else text

    def save(self, *args, **kwargs):
        # Capitalize fields
        self.front = self.capitalize_first(self.front)
        self.back = self.capitalize_first(self.back)

        if self.explanation:
            self.explanation = self.capitalize_first(self.explanation)
        else:
            self.explanation = f"{self.front} means {self.back}"

        super().save(*args, **kwargs)


class UserLanguageProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    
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


class Question(models.Model):
    TYPE_CHOICES = [
        ("mcq", "Multiple Choice"),
        ("tf", "True / False"),
    ]

    SCOPE_CHOICES = [
        ("lesson", "Lesson"),
        ("module", "Module"),
    ]

    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default="mcq")
    scope = models.CharField(max_length=10, choices=SCOPE_CHOICES, default="lesson")

    lesson = models.ForeignKey("Lesson", null=True, blank=True, on_delete=models.CASCADE)
    module = models.ForeignKey("Module", null=True, blank=True, on_delete=models.CASCADE)

    flashcard = models.ForeignKey(
        Flashcard,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="questions"
    )

    prompt = models.TextField()
    points = models.IntegerField(default=10)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["flashcard", "type", "scope"],
                name="unique_question_per_flashcard_type_scope"
            )
        ]
    
    def clean(self):
        if not self.lesson and not self.module:
            raise ValidationError("Question must belong to a lesson or module")
        if self.lesson and self.module:
            raise ValidationError("Question cannot belong to both lesson and module")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def explanation(self):
        if self.flashcard:
            return self.flashcard.explanation
        return ""

    def __str__(self):
        return self.prompt[:60]
    

class QuestionChoice(models.Model):
    question = models.ForeignKey(Question, related_name="choices", on_delete=models.CASCADE)

    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text
    
class CurriculumImport(models.Model):
    data = models.TextField()

    def __str__(self):
        return "Curriculum Import"
    

# models.py

class StoreItem(models.Model):
    name = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    price = models.PositiveIntegerField()

    reward_field = models.CharField(max_length=100)

    reward_amount = models.PositiveIntegerField(default=1)

    image = models.ImageField(
        upload_to="store_items/",
        blank=True,
        null=True
    )

    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name