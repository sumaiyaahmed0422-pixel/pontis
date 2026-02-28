from django.shortcuts import render, HttpResponse
from .models import TodoItem
# Create your views here.
def home(request): #function to return a simple HttpResponse when the home page is accessed
    return render(request, "home.html")

def todos(request): #function to return a simple HttpResponse when the todos page is accessed
    items = TodoItem.objects.all() #get all the todo items from the database
    return render(request, "todos.html", {"todos": items})

def lessons(request):
    return render(request, "lessons.html")

def game(request):
    return render(request, "game.html")

def progress(request):
    return render(request, "progress.html")