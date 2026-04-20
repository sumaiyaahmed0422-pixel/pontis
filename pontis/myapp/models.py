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


# ============================================================
# QUESTION MODEL
# ------------------------------------------------------------
# This model stores Spanish quiz questions for the game page.
#
# Each Question record represents one multiple-choice question.
#
# Every question has:
# - a topic
# - a difficulty level from 1 to 8
# - the main prompt
# - four possible answers
# - one correct answer
# - a short explanation
#
# TOPICS USED:
# - numbers
# - animals
# - greetings
# - places
# - sentences
#
# DIFFICULTY SCALE:
# - 1 = easiest
# - 8 = hardest
#
# GAME USAGE:
# The game page filters questions by difficulty and randomly
# selects one active question at a time.
# ============================================================
class Question(models.Model):
    TOPIC_CHOICES = [
        ("numbers", "Numbers"),
        ("animals", "Animals"),
        ("greetings", "Greetings"),
        ("places", "Places"),
        ("sentences", "Sentences"),
    ]

    # --------------------------------------------------------
    # topic
    # --------------------------------------------------------
    # Stores the category of the question.
    # Example values:
    # - numbers
    # - animals
    # - greetings
    topic = models.CharField(max_length=20, choices=TOPIC_CHOICES)

    # --------------------------------------------------------
    # difficulty
    # --------------------------------------------------------
    # Stores the difficulty level of the question.
    # Expected range is 1 through 8.
    difficulty = models.PositiveSmallIntegerField()

    # --------------------------------------------------------
    # prompt
    # --------------------------------------------------------
    # The actual question text shown to the player.
    prompt = models.TextField()

    # --------------------------------------------------------
    # answer choices
    # --------------------------------------------------------
    # Four possible answers shown on the game page.
    # One of these will match correct_answer exactly.
    choice_a = models.CharField(max_length=255)
    choice_b = models.CharField(max_length=255)
    choice_c = models.CharField(max_length=255)
    choice_d = models.CharField(max_length=255)

    # --------------------------------------------------------
    # correct_answer
    # --------------------------------------------------------
    # Stores the exact correct answer string.
    # The selected answer is compared directly to this field.
    correct_answer = models.CharField(max_length=255)

    # --------------------------------------------------------
    # explanation
    # --------------------------------------------------------
    # Optional educational explanation shown after answering.
    explanation = models.TextField(blank=True)

    # --------------------------------------------------------
    # is_active
    # --------------------------------------------------------
    # Lets a question stay in the database but be hidden from
    # the game if needed.
    is_active = models.BooleanField(default=True)

    class Meta:
        # ----------------------------------------------------
        # ordering
        # ----------------------------------------------------
        # Default ordering when no custom order is specified.
        ordering = ["difficulty", "topic", "id"]

    def __str__(self):
        """
        Return a readable description of the question.

        Helpful in Django admin, Django shell, and debugging.
        """
        return f"Difficulty {self.difficulty} - {self.topic} - {self.prompt[:50]}"