from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name = "home"),  
    path("lessons/", views.lessons, name="lessons"),
    path("game/", views.game_page, name="game"),
    path("progress/", views.progress, name="progress"),
    path('game/', views.game_page, name='game'),
    path('game/practice/', views.practice_question, name='practice'),
    path('game/start/', views.start_game, name='start_game'),
]
