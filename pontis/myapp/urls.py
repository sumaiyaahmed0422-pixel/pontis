from django.urls import path
from .views import main_views, game_views

urlpatterns = [
    path("", main_views.home, name="home"),
    path("set-language/", main_views.set_language, name="set_language"),
    path("lessons/", main_views.lessons, name="lessons"),
    path("game/", main_views.game_page, name="game"),
    path("game/practice/", main_views.practice_question, name="practice"),
    path("game/play/", main_views.play_game, name="play_game"),
    path("end-game/", main_views.end_game, name="end_game"),
    path("progress/", main_views.progress, name="progress"),
    path("settings/", main_views.settings, name="settings"),
    path("collect-welcome-bonus/", main_views.collect_welcome_bonus, name="collect_welcome_bonus"),
    path("collect-daily-bonus/", main_views.collect_daily_bonus, name="collect_daily_bonus"),
    path('select-language/', main_views.select_language, name='select_language'),
    path("get-question/", game_views.get_question, name="get_question"),
    path("submit-answer/", game_views.submit_answer, name="submit_answer"),
    path("unlock-language/", main_views.unlock_language, name="unlock_language"),
    path("store/", main_views.store, name="store"),
    path("store/buy-blueprint/", main_views.buy_blueprint, name="buy_blueprint"),
    path("ajax/load-lessons/", main_views.load_lessons, name="ajax_load_lessons"),
]