from django.contrib import admin
from .models import (
    UserProfile,
    Language,
    Module,
    Lesson,
    Flashcard,
    UserLanguageProgress
)


# -------------------------
# USER SYSTEM
# -------------------------
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "lumber", "blueprints", "streak_count", "is_new_user")
    search_fields = ("user__username",)
    readonly_fields = ("id",)

@admin.register(UserLanguageProgress)
class UserLanguageProgressAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "language", "lp", "active")
    list_filter = ("language", "active")
    search_fields = ("user__username", "language__title")
    readonly_fields = ("id",)

# -------------------------
# CURRICULUM STRUCTURE
# -------------------------

@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ("id", "title",)
    search_fields = ("title",)
    readonly_fields = ("id",)

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "language", "order")
    list_filter = ("language",)
    ordering = ("language", "order")
    readonly_fields = ("id",)

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "module", "order")
    list_filter = ("module",)
    ordering = ("module", "order")
    readonly_fields = ("id",)

@admin.register(Flashcard)
class FlashcardAdmin(admin.ModelAdmin):
    list_display = ("id", "lesson", "order", "front", "back")
    list_filter = ("lesson",)
    ordering = ("lesson", "order")
    readonly_fields = ("id",)
