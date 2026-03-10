from django.shortcuts import render, HttpResponse
from .models import TodoItem
# Create your views here.
def home(request): #function to return a simple HttpResponse when the home page is accessed
    return render(request, "home.html")

def lessons(request):
    return render(request, "lessons.html")

def game_page(request):
def game_page(request):
    return render(request, "game.html")

from django.shortcuts import render

def progress(request):
<<<<<<< HEAD

    total_lp = 600
    next_stage_lp = 5000

    progress_percent = (total_lp / next_stage_lp) * 100

    context = {
        "total_lp": total_lp,
        "next_stage_lp": next_stage_lp,
        "progress_percent": progress_percent,
        "lumber": 12,
        "blueprints": 2,
        "active_language": "Spanish"
    }
    
    return render(request, "progress.html", context)
=======
    return render(request, "progress.html")

def practice_question(request):
    return render(request, "practice.html")

def start_game(request):
    return render(request, "play_game.html")
>>>>>>> feature/game-page
