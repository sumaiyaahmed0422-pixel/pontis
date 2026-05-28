from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from myapp.models import UserProfile, UserLanguageProgress

# =========================================================
# Signup Page View
# =========================================================
# Handles user registration using Django's built-in
# UserCreationForm. This view supports both GET and POST
# requests:
#
# GET  → Displays the signup form.
# POST → Processes the submitted form and creates a new user.
#
# If the form is valid, the new user is automatically logged in
# and redirected to the home page.

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            # Save the new user
            user = form.save()

            # Automatically log the user in
            login(request, user)

            # Get the profile created by the signal and initialize fields
            profile = user.userprofile
            profile.blueprints = 0
            profile.lumber = 0
            profile.is_new_user = True
            profile.streak_count = 0
            profile.save()

            # Redirect to home; homepage will handle popup display
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})