# URL configuration for authentication-related routes
# ---------------------------------------------------
# Defines the routes for:
#   - user signup (account creation)
#   - user login (authentication)
#   - user logout (session termination)

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    
    # -----------------------------------------------
    # Signup Route
    # -----------------------------------------------
    # Handles new user registration.
    # Uses a custom signup view defined in views.py
    # where a new User object is created after form
    # validation.
    path(
        'signup/', 
        views.signup_view, 
        name='signup'
    ),
    
    # -----------------------------------------------
    # Login Route
    # -----------------------------------------------
    # Uses Django's built-in LoginView to authenticate
    # users. The specified template renders the login
    # form and handles error display if authentication
    # fails.
    path(
        'login/', 
        auth_views.LoginView.as_view(template_name='registration/login.html'), 
        name='login'
    ),
    
    # -----------------------------------------------
    # Logout Route
    # -----------------------------------------------
    # Uses Django's built-in LogoutView to log the
    # user out and terminate their session. After
    # logout, the user is redirected to the login page.
    path(
        'logout/', 
         auth_views.LogoutView.as_view(next_page='login'), 
         name='logout'
    ),
]
