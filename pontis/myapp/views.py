from django.contrib.auth import logout as auth_logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.db import transaction
from .models import UserProfile, UserLanguageProgress

ALL_LANGUAGES = ["Spanish", "Portuguese", "Bengali"]


@login_required
def home(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    today = timezone.now().date()
    
    #Determine which modals to show
    new_user_popup = profile.is_new_user
    daily_bonus_available = profile.last_login_date != today
    daily_bonus_amount = 0

    if daily_bonus_available:
        #Calculate daily bonus to display
        if profile.last_login_date == today - timezone.timedelta(days=1):
            streak_count = profile.streak_count + 1
        else:
            streak_count = 1
        daily_bonus_amount = 7 if streak_count % 7 == 0 else 1

    # --------------------------
    # Build language dictionary
    # --------------------------
    langs = UserLanguageProgress.objects.filter(user=request.user)
    languages_status = {}

    for lang_name in ALL_LANGUAGES:
        lang_progress = langs.filter(language=lang_name).first()
        if lang_progress:
            languages_status[lang_name] = {
                "selected": lang_progress.active,
                "unlocked": True
            }
        else:
            languages_status[lang_name] = {
                "selected": False,
                "unlocked": False
            }

    active_lang = langs.filter(active=True).first()
    active_language = active_lang.language if active_lang else None

    return render(request, "home.html", {
        "profile": profile,
        "languages": languages_status,
        "new_user_popup": new_user_popup,
        "daily_bonus_available": daily_bonus_available,
        "daily_bonus_amount": daily_bonus_amount,
        "active_language": active_language
    })


@login_required
def collect_welcome_bonus(request):
    """Called when user clicks 'collect' on welcome popup"""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    profile = request.user.userprofile
    if not profile.is_new_user:
        return JsonResponse({"success": False, "error": "Already collected"})

    #Granted reward
    profile.blueprints += 2
    profile.is_new_user = False
    profile.save()

    return JsonResponse({
        "success": True, 
        "blueprints": profile.blueprints
    })


@login_required
def collect_daily_bonus(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    profile = request.user.userprofile
    today = timezone.now().date()

    # Prevent double-claim
    if profile.last_login_date == today:
        return JsonResponse({"success": False, "error": "Already collected today"})

    # --------------------------
    # Update streak
    # --------------------------
    if profile.last_login_date == today - timezone.timedelta(days=1):
        profile.streak_count += 1
    else:
        profile.streak_count = 1

    # --------------------------
    # Calculate reward
    # --------------------------
    bonus = 7 if profile.streak_count % 7 == 0 else 1

    # --------------------------
    # Apply reward
    # --------------------------
    profile.lumber += bonus
    profile.last_login_date = today
    profile.save()

    return JsonResponse({
        "success": True,
        "lumber": profile.lumber,
        "streak": profile.streak_count,
        "bonus": bonus
    })


@login_required
def set_language(request):
    """Called when user selects a language from the dropdown"""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    lang_name = request.POST.get("language")
    if lang_name not in ALL_LANGUAGES:
        return JsonResponse({"success": False, "error": "Invalid language"})

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    with transaction.atomic():
        # Check if this is the first time selecting this language
        first_time_selection = not UserLanguageProgress.objects.filter(
            user=request.user, language=lang_name
        ).exists()

        # Check if this is the user's very first language ever
        first_language_ever = not UserLanguageProgress.objects.filter(user=request.user).exists()

        
        # Deduct 1 blueprint for the first language
        if first_time_selection:
            
            if profile.blueprints < 1:
                return JsonResponse({"success": False, "error": "Not enough blueprints to unlock"})
            profile.blueprints -= 1
            profile.save()
        
        # Create or get language progress
        lang_progress, _ = UserLanguageProgress.objects.get_or_create(
            user=request.user,
            language=lang_name,
            defaults={"active": True, "lp": 500 if first_language_ever else 0}
        )

        # Deactivate other languages
        UserLanguageProgress.objects.filter(user=request.user).exclude(id=lang_progress.id).update(active=False)
        lang_progress.active = True
        lang_progress.save()

    return JsonResponse({
        "success": True,
        "message": f"{lang_name} selected",
        "new_user_bonus": first_language_ever,
        "language": lang_name,
        "lp": lang_progress.lp,
        "blueprints": profile.blueprints
    })


@login_required
def add_lp(request):
    """Add LP to user's active language"""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    lang_name = request.POST.get("language")
    lp_to_add = int(request.POST.get("lp", 0))

    lang_progress = UserLanguageProgress.objects.filter(user=request.user, language=lang_name).first()
    if not lang_progress:
        return JsonResponse({"success": False, "error": "Language not found"})

    lang_progress.lp += lp_to_add
    lang_progress.save()

    profile = request.user.userprofile

    return JsonResponse({
        "success": True, 
        "lp": lang_progress.lp,
        "lumber": profile.lumber,
        "blueprints": profile.blueprints
    })


@login_required
def lessons(request):
    active_lang = UserLanguageProgress.objects.filter(user=request.user, active=True).first()
    if not active_lang:
        return redirect("home")
    return render(request, "lessons.html")


@login_required
def game_page(request):
    active_lang = UserLanguageProgress.objects.filter(user=request.user, active=True).first()
    if not active_lang:
        return redirect("home")
    return render(request, "game.html")


@login_required
def progress(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    active_lang = UserLanguageProgress.objects.filter(user=request.user, active=True).first()
    total_lp = active_lang.lp if active_lang else 0

    next_stage_lp = 5000
    progress_percent = (total_lp / next_stage_lp) * 100 if next_stage_lp > 0 else 0

    if total_lp >= 5000:
        stage_name = "Caterpillar"
        stage_icon = "icons/caterpillar.png"
    else:
        stage_name = "Egg"
        stage_icon = "icons/egg.png"

    active_language_name = active_lang.language if active_lang else "None"

    context = {
        "total_lp": total_lp,
        "next_stage_lp": next_stage_lp,
        "progress_percent": progress_percent,
        "lumber": profile.lumber,
        "blueprints": profile.blueprints,
        "active_language": active_language_name,
        "stage_name": stage_name,
        "stage_icon": stage_icon
    }
    return render(request, "progress.html", context)


@login_required
def settings(request):
    profile = request.user.userprofile
    today = timezone.now().date()

    if request.method == "POST":
        if "delete_account" in request.POST:
            user = request.user
            auth_logout(request)
            user.delete()
            return redirect("/signup/")  # Or wherever you want to redirect after deletion

    context = {
        "username": request.user.username,
        "streak": profile.streak_count,
        "current_date": today,
    }
    return render(request, "settings.html", context)

@login_required
def practice_question(request):
    return render(request, "practice.html")


@login_required
def start_game(request):
    return render(request, "play_game.html")

