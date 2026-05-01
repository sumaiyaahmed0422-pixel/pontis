import json
from datetime import timedelta

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from myapp.models import (
    UserProfile,
    UserLanguageProgress,
    Language,
    Question,
    QuestionChoice,
    Lesson,
    Module
)


# =====================================================
# LANGUAGE + LP TESTS
# =====================================================
class FirstLanguageLPTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="user1",
            password="pass123"
        )

        # SAFE: assumes signal creates profile
        self.profile = self.user.userprofile
        self.profile.blueprints = 5
        self.profile.lumber = 0
        self.profile.save()

        self.language = Language.objects.create(title="Spanish")

        self.client.login(username="user1", password="pass123")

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

    def test_bonus_only_once(self):
        lang2 = Language.objects.create(title="French")

        self.client.post(reverse("unlock_language"), {"language": "Spanish"})
        self.client.post(reverse("unlock_language"), {"language": "French"})

        self.client.post(reverse("set_language"), {"language": "Spanish"})
        self.client.post(reverse("set_language"), {"language": "French"})

        progress2 = UserLanguageProgress.objects.get(
            user=self.user,
            language=lang2
        )

        self.assertEqual(progress2.lp, 0)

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


# =====================================================
# LUMBER SYSTEM TESTS
# =====================================================
class LumberSystemTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="user2",
            password="pass123"
        )

        self.profile = self.user.userprofile
        self.profile.lumber = 100
        self.profile.blueprints = 0
        self.profile.streak_count = 0
        self.profile.last_login_date = None
        self.profile.save()

        self.client.login(username="user2", password="pass123")

    def test_buy_blueprint_success(self):
        self.profile.lumber = 100
        self.profile.save()

        self.client.post(reverse("buy_blueprint"))

        self.profile.refresh_from_db()

        self.assertEqual(self.profile.lumber, 50)
        self.assertEqual(self.profile.blueprints, 1)

    def test_buy_blueprint_insufficient_funds(self):
        self.profile.lumber = 10
        self.profile.blueprints = 0
        self.profile.save()

        response = self.client.post(reverse("buy_blueprint"))

        self.profile.refresh_from_db()

        self.assertEqual(self.profile.lumber, 10)
        self.assertEqual(self.profile.blueprints, 0)

        self.assertFalse(response.json()["success"])
        self.assertEqual(response.json()["error"], "Not enough lumber.")


class LumberEarningTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="user3",
            password="pass123"
        )

        self.profile, _ = UserProfile.objects.get_or_create(
            user=self.user,
            defaults={
                "lumber": 0,
                "streak_count": 0,
                "last_login_date": None
            }
        )

        self.client.login(username="user3", password="pass123")


    def test_no_double_claim_same_day(self):
        today = timezone.now().date()

        # FORCE state so first claim is valid
        self.profile.lumber = 0
        self.profile.streak_count = 1
        self.profile.last_login_date = today
        self.profile.save()

        before = self.profile.lumber

        response = self.client.post(reverse("collect_daily_bonus"))

        self.profile.refresh_from_db()

        self.assertEqual(self.profile.lumber, before)
        self.assertIn("Already collected", response.json()["error"])