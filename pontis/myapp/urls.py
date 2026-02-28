from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name = "home"),  
    path("todos/", views.todos, name = "Todos"),
    path("lessons/", views.lessons, name="lessons"),
    path("game/", views.game, name="game"),
    path("progress/", views.progress, name="progress"),
]
