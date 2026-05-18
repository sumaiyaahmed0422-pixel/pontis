from django.db import transaction
from .models import (
    UserProfile,
    UserLanguageProgress,
    Flashcard,
    Question,
    QuestionChoice,
    Language,
    Module,
    Lesson,
)
import random


def select_first_language(user, language_name):
    """
    Called when a new user selects their first language.
    Grants 500 LP and sets this language as active.
    Deducts 1 blueprint from the user.
    """
    if UserLanguageProgress.objects.filter(user=user).exists():
        raise ValueError("User already has a language selected.")

    language = Language.objects.get(title=language_name)

    progress = UserLanguageProgress.objects.create(
        user=user,
        language=language,
        lp=500,
        active=True
    )

    profile = UserProfile.objects.get(user=user)

    if profile.blueprints > 0:
        profile.blueprints -= 1
        profile.save()

    return progress


# ============================================================
# QUESTION GENERATION
# ============================================================

def generate_mcq(card, scope="lesson"):
    if scope == "lesson":
        scope_filter = {"lesson": card.lesson}
    elif scope == "module":
        scope_filter = {"lesson__module": card.lesson.module}
    else:
        raise ValueError("Invalid scope")

    wrong_answers = list(
        Flashcard.objects
        .filter(**scope_filter)
        .exclude(id=card.id)
        .values_list("back", flat=True)
        .distinct()
    )

    random.shuffle(wrong_answers)
    wrong_answers = wrong_answers[:3]

    choices = list(dict.fromkeys(wrong_answers + [card.back]))

    while len(choices) < 4:
        choices.append(f"Option {len(choices) + 1}")

    random.shuffle(choices)

    with transaction.atomic():
        question, created = Question.objects.get_or_create(
            type="mcq",
            scope=scope,
            flashcard=card,
            defaults={
                "lesson": card.lesson if scope == "lesson" else None,
                "module": card.lesson.module if scope == "module" else None,
                "prompt": f"What does '{card.front}' mean?",
                "points": 10,
            }
        )

        if created:
            QuestionChoice.objects.bulk_create([
                QuestionChoice(
                    question=question,
                    text=choice,
                    is_correct=(choice == card.back)
                )
                for choice in choices
            ])

    return question


def generate_tf(card, scope="lesson"):
    fake = (
        Flashcard.objects
        .filter(lesson=card.lesson)
        .exclude(id=card.id)
        .first()
    )

    if not fake:
        return generate_mcq(card, scope)

    is_true = random.choice([True, False])

    if is_true:
        prompt = f"'{card.front}' means '{card.back}'. True or False?"
        correct_answer = True
    else:
        prompt = f"'{card.front}' means '{fake.back}'. True or False?"
        correct_answer = False

    with transaction.atomic():
        question, created = Question.objects.get_or_create(
            type="tf",
            scope=scope,
            flashcard=card,
            defaults={
                "lesson": card.lesson if scope == "lesson" else None,
                "module": card.lesson.module if scope == "module" else None,
                "prompt": prompt,
                "points": 5,
            }
        )

        if created:
            QuestionChoice.objects.bulk_create([
                QuestionChoice(question=question, text="True", is_correct=correct_answer),
                QuestionChoice(question=question, text="False", is_correct=not correct_answer),
            ])

    return question


# ============================================================
# SEEDING
# ============================================================

@transaction.atomic
def ensure_all_seed_data():
    seed_data = get_extra_language_seed_data()

    for language_title, modules in seed_data.items():
        language, _ = Language.objects.get_or_create(title=language_title)

        for module_order, (module_title, lessons) in enumerate(modules.items(), start=1):
            module, _ = Module.objects.get_or_create(
                language=language,
                order=module_order,
                defaults={"title": module_title}
            )

            module.title = module_title
            module.save()

            for lesson_order, (lesson_title, cards) in enumerate(lessons.items(), start=1):
                lesson, _ = Lesson.objects.get_or_create(
                    module=module,
                    order=lesson_order,
                    defaults={"title": lesson_title}
                )

                lesson.title = lesson_title
                lesson.save()

                existing_cards = list(lesson.flashcards.all().order_by("order"))
                should_rebuild = len(existing_cards) != len(cards)

                if not should_rebuild:
                    for old_card, desired in zip(existing_cards, cards):
                        if old_card.front != desired[0] or old_card.back != desired[1]:
                            should_rebuild = True
                            break

                if should_rebuild:
                    lesson.flashcards.all().delete()

                    for card_order, (front, back) in enumerate(cards, start=1):
                        Flashcard.objects.create(
                            lesson=lesson,
                            order=card_order,
                            front=front,
                            back=back,
                        )

                for card in lesson.flashcards.all():
                    generate_mcq(card, scope="lesson")
                    generate_tf(card, scope="lesson")
