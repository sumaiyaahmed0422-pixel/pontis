from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify


# =========================
# USER PROFILE
# =========================
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    lumber = models.IntegerField(default=0)
    blueprints = models.IntegerField(default=0)

    streak_count = models.IntegerField(default=0)
    last_login_date = models.DateField(null=True, blank=True)

    is_new_user = models.BooleanField(default=True)

    @property
    def get_active_lp(self):
        active = UserLanguageProgress.objects.filter(
            user=self.user,
            active=True
        ).select_related("language").first()

        return active.lp if active else 0

    def __str__(self):
        return self.user.username


# =========================
# LANGUAGE
# =========================
class Language(models.Model):
    title = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug and self.title:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1

            while Language.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


# =========================
# USER LANGUAGE PROGRESS
# =========================
class UserLanguageProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    language = models.ForeignKey(Language, on_delete=models.CASCADE)

    lp = models.IntegerField(default=0)
    active = models.BooleanField(default=False)

    last_accessed_plank = models.CharField(max_length=100, blank=True, null=True)
    last_accessed_nail = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_arch = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_plank = models.CharField(max_length=100, blank=True, null=True)
    last_unlocked_joist = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        unique_together = ("user", "language")
        ordering = ["user", "language"]

    def __str__(self):
        return f"{self.user.username} - {self.language.title}"


# =========================
# MODULE
# =========================
class Module(models.Model):
    language = models.ForeignKey(
        Language,
        on_delete=models.CASCADE,
        related_name="modules"
    )
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.language.title} - {self.title}"


# =========================
# LESSON
# =========================
class Lesson(models.Model):
    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name="lessons"
    )
    title = models.CharField(max_length=100)
    summary = models.TextField(blank=True)
    difficulty = models.PositiveSmallIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.module.title} - {self.title}"


# =========================
# FLASHCARD
# =========================
class Flashcard(models.Model):
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="flashcards"
    )
    front = models.CharField(max_length=255)
    back = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.lesson.title} - {self.front}"


# =========================
# QUESTION
# =========================
class Question(models.Model):
    TOPIC_CHOICES = [
        ("numbers", "Numbers"),
        ("animals", "Animals"),
        ("places", "Places"),
        ("colors", "Colors"),
        ("grocery", "Grocery List"),
        ("relations", "Relations"),
        ("career", "Career"),
        ("greetings", "Greetings"),
        ("proverbs", "Proverbs"),
        ("sentences", "Sentences"),
    ]

    topic = models.CharField(max_length=50, choices=TOPIC_CHOICES)
    difficulty = models.PositiveSmallIntegerField(default=1)
    prompt = models.TextField()

    choice_a = models.CharField(max_length=255)
    choice_b = models.CharField(max_length=255)
    choice_c = models.CharField(max_length=255)
    choice_d = models.CharField(max_length=255)

    correct_answer = models.CharField(max_length=255)
    explanation = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["difficulty", "topic", "id"]

    def __str__(self):
        return f"Difficulty {self.difficulty} - {self.topic}"