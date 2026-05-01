import json

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from myapp.models import (
    UserProfile,
    UserLanguageProgress,
    Language,
    Question,
    QuestionChoice,
    Lesson,
    Module
)


class FirstLanguageLPTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="user1",
            password="pass123"
        )

        self.profile = UserProfile.objects.create(
            user=self.user,
            blueprints=5
        )

        self.language = Language.objects.create(title="Spanish")

        self.client.login(username="user1", password="pass123")

    # -----------------------------------------
    # TEST: First language gives 500 LP
    # -----------------------------------------
    def test_first_language_bonus_awarded(self):
        self.client.post(reverse("unlock_language"), {
            "language": "Spanish"
        })

        self.client.post(reverse("set_language"), {
            "language": "Spanish"
        })

        progress = UserLanguageProgress.objects.get(
            user=self.user,
            language=self.language
        )

        self.assertEqual(progress.lp, 500)

    # -----------------------------------------
    # TEST: Bonus only once
    # -----------------------------------------
    def test_bonus_only_once(self):
        lang2 = Language.objects.create(title="French")

        self.client.post(reverse("unlock_language"), {"language": "Spanish"})
        self.client.post(reverse("unlock_language"), {"language": "French"})

        # First → gets bonus
        self.client.post(reverse("set_language"), {"language": "Spanish"})

        # Second → should NOT get bonus
        self.client.post(reverse("set_language"), {"language": "French"})

        progress2 = UserLanguageProgress.objects.get(
            user=self.user,
            language=lang2
        )

        self.assertEqual(progress2.lp, 0)

    # -----------------------------------------
    # TEST: LP persists after logout/login
    # -----------------------------------------
    def test_lp_persistence_across_sessions(self):
        self.client.post(reverse("unlock_language"), {
            "language": "Spanish"
        })

        self.client.post(reverse("set_language"), {
            "language": "Spanish"
        })

        self.client.logout()
        self.client.login(username="user1", password="pass123")

        progress = UserLanguageProgress.objects.get(
            user=self.user,
            language=self.language
        )

        self.assertEqual(progress.lp, 500)


class GameLPFlowTests(TestCase):

    def setUp(self):
        self.client = Client()

        # -------------------------
        # USER SETUP
        # -------------------------
        self.user = User.objects.create_user(
            username="player",
            password="pass123"
        )

        self.profile = UserProfile.objects.create(user=self.user)

        self.language = Language.objects.create(title="Spanish")

        # Active language (IMPORTANT for end_game)
        self.progress = UserLanguageProgress.objects.create(
            user=self.user,
            language=self.language,
            active=True,
            lp=0
        )

        self.client.login(username="player", password="pass123")

        # -------------------------
        # CONTENT SETUP
        # -------------------------
        self.module = Module.objects.create(title="Module 1")
        self.lesson = Lesson.objects.create(title="Lesson 1", module=self.module)

    # -----------------------------------------
    # Helper: Create valid question
    # -----------------------------------------
    def create_question(self, points=10):
        q = Question.objects.create(
            type="mcq",
            scope="lesson",
            lesson=self.lesson,
            prompt="Test Q",
            points=points
        )

        correct = QuestionChoice.objects.create(
            question=q,
            text="Correct",
            is_correct=True
        )

        QuestionChoice.objects.create(
            question=q,
            text="Wrong",
            is_correct=False
        )

        return q, correct.text

    # =====================================================
    # 1. TEST: submit_answer updates session score
    # =====================================================
    def test_submit_answer_adds_to_session_score(self):
        q, correct = self.create_question(points=15)

        session = self.client.session
        session["game_score"] = 0
        session.save()

        self.client.post(
            reverse("submit_answer"),
            data=json.dumps({
                "question_id": q.id,
                "selected_answer": correct
            }),
            content_type="application/json"
        )

        session = self.client.session
        self.assertEqual(session["game_score"], 15)

    # =====================================================
    # 2. TEST: wrong answer does NOT add score
    # =====================================================
    def test_wrong_answer_does_not_increase_score(self):
        q, _ = self.create_question(points=20)

        session = self.client.session
        session["game_score"] = 0
        session.save()

        self.client.post(
            reverse("submit_answer"),
            data=json.dumps({
                "question_id": q.id,
                "selected_answer": "Wrong"
            }),
            content_type="application/json"
        )

        session = self.client.session
        self.assertEqual(session["game_score"], 0)

    # =====================================================
    # 3. TEST: end_game transfers session score → DB LP
    # =====================================================
    def test_end_game_adds_score_to_lp(self):
        session = self.client.session
        session["game_score"] = 50
        session.save()

        response = self.client.post(
            reverse("end_game"),
            data=json.dumps({
                "score": 50,
                "lesson_id": self.lesson.id
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)

        self.progress.refresh_from_db()
        self.assertEqual(self.progress.lp, 50)

    # =====================================================
    # 4. TEST: multiple answers accumulate → then persist
    # =====================================================
    def test_full_game_flow_accumulates_and_persists(self):
        q1, correct1 = self.create_question(points=10)
        q2, correct2 = self.create_question(points=20)

        session = self.client.session
        session["game_score"] = 0
        session.save()

        # Answer 1
        self.client.post(reverse("submit_answer"),
            data=json.dumps({
                "question_id": q1.id,
                "selected_answer": correct1
            }),
            content_type="application/json"
        )

        # Answer 2
        self.client.post(reverse("submit_answer"),
            data=json.dumps({
                "question_id": q2.id,
                "selected_answer": correct2
            }),
            content_type="application/json"
        )

        # End game → persist
        self.client.post(reverse("end_game"),
            data=json.dumps({
                "score": 30,
                "lesson_id": self.lesson.id
            }),
            content_type="application/json"
        )

        self.progress.refresh_from_db()
        self.assertEqual(self.progress.lp, 30)

    # =====================================================
    # 5. TEST: no active language → error
    # =====================================================
    def test_end_game_without_active_language_fails(self):
        self.progress.active = False
        self.progress.save()

        response = self.client.post(
            reverse("end_game"),
            data=json.dumps({
                "score": 10,
                "lesson_id": self.lesson.id
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)

        # LP should NOT change
        self.progress.refresh_from_db()
        self.assertEqual(self.progress.lp, 0)