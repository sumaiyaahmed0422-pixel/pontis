from django.core.management.base import BaseCommand
from django.db import transaction

from myapp.models import Module, Lesson, Flashcard, Question
from myapp.services import generate_mcq, generate_tf


class Command(BaseCommand):
    help = "Generate MCQ and TF questions from flashcards (lesson + module scopes)"

    # -----------------------------
    # DUPLICATE CHECK
    # -----------------------------
    def question_exists(self, card, q_type, scope):
        return Question.objects.filter(
            flashcard=card,
            type=q_type,
            scope=scope
        ).exists()

    # -----------------------------
    # GENERATE FOR A SET OF CARDS
    # -----------------------------
    def generate_for_cards(self, cards, scope, label):
        created = 0
        skipped = 0

        for card in cards:

            # MCQ
            if not self.question_exists(card, "mcq", scope):
                try:
                    generate_mcq(card, scope=scope)
                    created += 1
                    self.stdout.write(f"[MCQ] {label} → Card {card.id}")
                except Exception as e:
                    self.stdout.write(f"[MCQ ERROR] Card {card.id}: {e}")
            else:
                skipped += 1

            # TF
            if not self.question_exists(card, "tf", scope):
                try:
                    generate_tf(card, scope=scope)
                    created += 1
                    self.stdout.write(f"[TF] {label} → Card {card.id}")
                except Exception as e:
                    self.stdout.write(f"[TF ERROR] Card {card.id}: {e}")
            else:
                skipped += 1

        return created, skipped

    # -----------------------------
    # MAIN COMMAND
    # -----------------------------
    def handle(self, *args, **kwargs):

        total_created = 0
        total_skipped = 0

        with transaction.atomic():

            # ======================================
            # 1. LESSON-LEVEL QUESTIONS
            # ======================================
            for lesson in Lesson.objects.all():
                cards = lesson.flashcards.all()

                created, skipped = self.generate_for_cards(
                    cards=cards,
                    scope="lesson",
                    label=f"Lesson: {lesson.title}"
                )

                total_created += created
                total_skipped += skipped

            # ======================================
            # 2. MODULE-LEVEL QUESTIONS
            # ======================================
            for module in Module.objects.all():
                cards = Flashcard.objects.filter(lesson__module=module)

                created, skipped = self.generate_for_cards(
                    cards=cards,
                    scope="module",
                    label=f"Module: {module.title}"
                )

                total_created += created
                total_skipped += skipped

        self.stdout.write(self.style.SUCCESS(
            f"\nDONE\nCreated: {total_created}\nSkipped: {total_skipped}"
        ))