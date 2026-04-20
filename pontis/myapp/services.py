from .models import (
    UserProfile,
    UserLanguageProgress,
    Flashcard,
    Question,
    QuestionChoice,
    Language
)
from django.db import transaction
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

    choices = list(set(wrong_answers + [card.back]))
    random.shuffle(choices)

    with transaction.atomic():
        question = Question.objects.create(
            type="mcq",
            scope=scope,
            lesson=card.lesson if scope == "lesson" else None,
            module=card.lesson.module if scope == "module" else None,
            flashcard=card,
            prompt=f"What does '{card.front}' mean?",
            points=10
        )

        QuestionChoice.objects.bulk_create([
            QuestionChoice(
                question=question,
                text=c,
                is_correct=(c == card.back)
            )
            for c in choices
        ])

    return question



def generate_tf(card, scope="lesson"):
    is_true = random.choice([True, False])

    if is_true:
        prompt = f"'{card.front}' means '{card.back}'. True or False?"
        correct_answer = True
    else:
        fake = Flashcard.objects.filter(
            lesson=card.lesson
        ).exclude(id=card.id).first()

        if not fake:
            return generate_mcq(card, scope)

        prompt = f"'{card.front}' means '{fake.back}'. True or False?"
        correct_answer = False

    with transaction.atomic():
        question = Question.objects.create(
            type="tf",
            scope=scope,
            lesson=card.lesson if scope == "lesson" else None,
            module=card.lesson.module if scope == "module" else None,
            flashcard=card,
            prompt=prompt,
            points=5
        )

        QuestionChoice.objects.bulk_create([
            QuestionChoice(question=question, text="True", is_correct=correct_answer),
            QuestionChoice(question=question, text="False", is_correct=not correct_answer),
        ])

    return question