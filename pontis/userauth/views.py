from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required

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
    
    # If the form is submitted
    if request.method == 'POST':
        
        # Create a form instance with submitted data
        form = UserCreationForm(request.POST)
        
        # Validate the form input
        if form.is_valid():
            
            # Save the new user to the database
            user = form.save()
            
            # Automatically log the user in after signup
            login(request, user) 
            
            # Redirect the user to the home page
            return redirect('home')
    else:
        
        # If the request is GET, display an empty signup form
        form = UserCreationForm()
    
    # Render the signup template and pass the form to it
    return render(request, 'registration/signup.html', {'form': form})