# myapp/services.py
from .models import UserProfile, UserLanguageProgress

def select_first_language(user, language_name):
    """
    Called when a new user selects their first language.
    Grants 500 LP and sets this language as active.
    Deducts 1 blueprint from the user.
    """
    if UserLanguageProgress.objects.filter(user=user).exists():
        raise ValueError("User already has a language selected.")

    progress = UserLanguageProgress.objects.create(
        user=user,
        language=language_name,
        lp=500,
        active=True
    )

    profile = UserProfile.objects.get(user=user)
    if profile.blueprints > 0:
        profile.blueprints -= 1
        profile.save()

    return progress