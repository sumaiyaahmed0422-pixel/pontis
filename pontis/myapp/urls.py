from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("set-language/", views.set_language, name="set_language"),
    path("unlock-language/", views.unlock_language, name="unlock_language"),
    path("lessons/", views.lessons, name="lessons"),
    path("game/", views.game_page, name="game"),
    path("game/practice/", views.practice_question, name="practice"),
    path("game/start/", views.start_game, name="start_game"),
    path("progress/", views.progress, name="progress"),
    path("settings/", views.settings, name="settings"),
    path("collect-welcome-bonus/", views.collect_welcome_bonus, name="collect_welcome_bonus"),
    path("collect-daily-bonus/", views.collect_daily_bonus, name="collect_daily_bonus"),
    path('select-language/', views.select_language, name='select_language'),
    path("store/", views.store, name="store"),
    path("store/buy-blueprint/", views.buy_blueprint, name="buy_blueprint"),
]