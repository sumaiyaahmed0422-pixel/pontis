from django.contrib import admin
from .models import (
    UserProfile,
    Language,
    Module,
    Lesson,
    Flashcard,
    UserLanguageProgress,
    Question,
    QuestionChoice,
    CurriculumImport,
    StoreItem
)
import json
from .forms import FlashcardAdminForm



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
    form = FlashcardAdminForm

    fields = (
        "id",
        "language",
        "lesson",
        "order",
        "front",
        "back",
        "explanation",
        "audio",
    )

    class Media:
        js = ("admin/js/flashcard_admin.js",)

    list_display = ("id", "lesson", "order", "front", "back")
    list_filter = ("lesson__module__language", "lesson__module", "lesson")

    ordering = ("lesson", "order")
    readonly_fields = ("id",)


class QuestionChoiceInline(admin.TabularInline):
    model = QuestionChoice
    extra = 2

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "prompt",
        "type",
        "scope",
        "get_lesson",
        "get_module",
        "points",
    )

    list_filter = ("type", "scope", "lesson__title", "module__title")
    search_fields = ("prompt", "lesson__title", "module__title")

    inlines = [QuestionChoiceInline]

    def get_lesson(self, obj):
        return obj.lesson.title if obj.lesson else "-"
    get_lesson.short_description = "Lesson"

    def get_module(self, obj):
        return obj.module.title if obj.module else "-"
    get_module.short_description = "Module"


@admin.register(QuestionChoice)
class QuestionChoiceAdmin(admin.ModelAdmin):
    list_display = ("question", "text", "is_correct")
    list_filter = ("is_correct",)


@admin.register(CurriculumImport)
class CurriculumImportAdmin(admin.ModelAdmin):
    list_display = ("id",)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        data = json.loads(obj.data)

        for item in data:
            lesson = Lesson.objects.get(id=item["lesson_id"])

            Flashcard.objects.get_or_create(
                lesson=lesson,
                order=item["order"],
                defaults={
                    "front": item["front"],
                    "back": item["back"],
                    "explanation": item.get("explanation", "")
                }
            )


@admin.register(StoreItem)
class StoreItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "price",
        "reward_field",
        "reward_amount",
        "active",
    )

    list_filter = ("active", "reward_field")

    search_fields = ("name",)

    readonly_fields = ("id",)