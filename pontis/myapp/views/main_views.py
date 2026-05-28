from django.contrib.auth import logout as auth_logout
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.db import transaction
import json
from ..models import (
    UserProfile,
    UserLanguageProgress,
    Language,
    Module,
    Lesson,
    Question,
    QuestionChoice,
    StoreItem
)

STAGES = [
    {"name": "Egg", "lp_required": 0, "icon": "icons/egg.png"},
    {"name": "Caterpillar", "lp_required": 5000, "icon": "icons/caterpillar.png"},
    {"name": "Cocoon", "lp_required": 7500, "icon": "icons/cocoon.png"},
    {"name": "Butterfly", "lp_required": 10000, "icon": "icons/butterfly.png"},
]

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

    return render(request, "home.html", {
        "profile": profile,
        "new_user_popup": new_user_popup,
        "daily_bonus_available": daily_bonus_available,
        "daily_bonus_amount": daily_bonus_amount,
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
def lessons(request):
    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    if not active_lang:
        return redirect("select_language")

    language = active_lang.language
    modules = (
        Module.objects
        .filter(language=language)
        .prefetch_related("lessons__flashcards")
        .order_by("order")
    )

    lessons_data = []

    for module in modules:
        module_data = {
            "id": module.id,
            "title": module.title,
            "lessons": []
        }

        for lesson in module.lessons.all():
            lesson_data = {
                "id": lesson.id,
                "title": lesson.title,
                "flashcards": [
                    {
                        "front": fc.front,
                        "back": fc.back,
                        "audio": fc.audio.url if fc.audio else None,
                    }
                    for fc in lesson.flashcards.all().order_by("order")
                ]
            }

            module_data["lessons"].append(lesson_data)

        lessons_data.append(module_data)

    return render(request, "lessons.html", {
        "language": language,
        "modules": modules,
        "lessons_json": json.dumps(lessons_data)
    })



@login_required
def game_page(request):
    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    if not active_lang:
        return redirect("select_language")

    language = active_lang.language

    modules = (
        Module.objects
        .filter(language=language)
        .prefetch_related("lessons__flashcards")
        .order_by("order")
    )

    lessons_data = []

    for module in modules:
        module_data = {
            "id": module.id,
            "title": module.title,
            "lessons": []
        }

        for lesson in module.lessons.all():
            lesson_data = {
                "id": lesson.id,
                "title": lesson.title,
                "module_id": module.id,
                # OPTIONAL: add score/completion later
                "score": 0
            }

            module_data["lessons"].append(lesson_data)

        lessons_data.append(module_data)

    return render(request, "game.html", {
        "lessons_json": json.dumps(lessons_data),
        "profile": request.user.userprofile  # if you're using LP display
    })


@login_required
def progress(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    active_lang = UserLanguageProgress.objects.select_related("language").filter(
        user=request.user, 
        active=True
    ).first()
    langs = UserLanguageProgress.objects.filter(user=request.user)

    total_lp = active_lang.lp if active_lang else 0
    active_language_name = active_lang.language if active_lang else "None"

    # --------------------------
    # Determine current + next stage
    # --------------------------
    current_stage = STAGES[0]
    next_stage = None

    for i, stage in enumerate(STAGES):
        if total_lp >= stage["lp_required"]:
            current_stage = stage
            if i + 1 < len(STAGES):
                next_stage = STAGES[i + 1]

    # If max stage reached
    if not next_stage:
        next_stage_lp = current_stage["lp_required"]
        progress_percent = 100
    else:
        next_stage_lp = next_stage["lp_required"]
        prev_lp = current_stage["lp_required"]

        progress_percent = (
            (total_lp - prev_lp) / (next_stage_lp - prev_lp)
        ) * 100

    # --------------------------
    # Language selection state
    # --------------------------
    languages = Language.objects.all()
    user_langs = UserLanguageProgress.objects.filter(user=request.user)


    lang_data = {}
    for lang in languages:
        prog = user_langs.filter(language=lang).first()
        lang_data[lang.title] = {
            "selected": prog.active if prog else False,
            "unlocked": prog is not None
        }


    context = {
        "total_lp": total_lp,
        "next_stage_lp": next_stage_lp,
        "progress_percent": progress_percent,

        "lumber": profile.lumber,
        "blueprints": profile.blueprints,

        "active_language": active_language_name,
        "languages": lang_data,

        "stage_name": current_stage["name"],
        "stage_icon": current_stage["icon"],

        "next_stage_name": next_stage["name"] if next_stage else "MAX",

        "stages": STAGES,  # for evolution table
    }

    return render(request, "progress.html", context)

@login_required
def settings(request):
    profile = request.user.userprofile
    today = timezone.now().date()

    if request.method == "POST" and "delete_account" in request.POST:
        user = request.user
        auth_logout(request)
        user.delete()
        return redirect("/signup/")
    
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
def play_game(request):
    lesson_id = request.GET.get("lesson_id")
    module_id = request.GET.get("module_id")

    # -------------------------
    # LESSON MODE
    # -------------------------
    if lesson_id:
        questions = Question.objects.filter(
            lesson_id=lesson_id
        ).prefetch_related("choices")

        return render(request, "play.html", {
            "lesson_id": lesson_id,
            "module_id": None
        })

    # -------------------------
    # BOSS MODE (MODULE)
    # -------------------------
    if module_id:
        questions = Question.objects.filter(
            module_id=module_id,
            scope="module"
        ).prefetch_related("choices")

        return render(request, "play.html", {
            "lesson_id": None,
            "module_id": module_id
        })

    return redirect("lessons")

@login_required
def end_game(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            score = data.get("score", 0)
            lesson_id = data.get("lesson_id")

            # get user's active language progress
            progress = UserLanguageProgress.objects.filter(
                user=request.user,
                active=True
            ).first()

            if progress:
                progress.lp += score
                progress.save()

            return JsonResponse({
                "final_score": score,
                "lp": progress.lp if progress else 0
            })

        except Exception as e:
            print("END GAME ERROR:", e)
            return JsonResponse({"error": "Server error"}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)

@login_required
def select_language(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    languages = Language.objects.all()
    user_langs = UserLanguageProgress.objects.filter(user=request.user)

    data = {}
    for lang in languages:
        prog = user_langs.filter(language=lang).first()
        data[lang.title] = {
            "selected": prog.active if prog else False,
            "unlocked": prog is not None
        }

    return render(request, "select_language.html", {
        "profile": profile,
        "languages": data,
    })


@require_POST
@login_required
def unlock_language(request):
    lang_name = request.POST.get("language")

    language = get_object_or_404(Language, title=lang_name)
    profile = request.user.userprofile

    with transaction.atomic():
        if UserLanguageProgress.objects.filter(user=request.user, language=language).exists():
            return JsonResponse({"success": False, "error": "Already unlocked"})

        if profile.blueprints < 1:
            return JsonResponse({"success": False, "error": "Not enough blueprints"})

        profile.blueprints -= 1
        profile.save()

        UserLanguageProgress.objects.create(
            user=request.user,
            language=language,
            active=False,
            lp=0
        )

    return JsonResponse({
        "success": True,
        "unlocked": language.title,
        "blueprints": profile.blueprints
    })


@login_required
def set_language(request):
    """Called when user selects a language from the dropdown"""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    lang_name = request.POST.get("language")


    language = get_object_or_404(Language, title=lang_name)
    profile = request.user.userprofile

    with transaction.atomic():
        try:
            lang_progress = UserLanguageProgress.objects.get(
                user=request.user,
                language=language
            )
        except UserLanguageProgress.DoesNotExist:
            return JsonResponse({"success": False, "error": "Language not unlocked"})

        
        # Check if user has any language ever ACTIVE
        first_language_ever = not UserLanguageProgress.objects.filter(user=request.user, active=True).exists()
        
        # Give bonus ONLY once
        if first_language_ever:
            lang_progress.lp += 500

        # Deactivate other languages
        UserLanguageProgress.objects.filter(user=request.user).exclude(id=lang_progress.id).update(active=False)
        
        #Activate this one
        lang_progress.active = True
        lang_progress.save()

    # --------------------------
    # Determine stage and progress
    # --------------------------
    total_lp = lang_progress.lp
    current_stage = STAGES[0]
    next_stage = None
    
    for i, stage in enumerate(STAGES):
        if total_lp >= stage["lp_required"]:
            current_stage = stage
            if i + 1 < len(STAGES):
                next_stage = STAGES[i + 1]

    if not next_stage:
        next_stage_lp = current_stage["lp_required"]
        progress_percent = 100
    else:
        next_stage_lp = next_stage["lp_required"]
        prev_lp = current_stage["lp_required"]
        progress_percent = (total_lp - prev_lp) / (next_stage_lp - prev_lp) * 100

    
    return JsonResponse({
        "success": True,
        "message": f"{language.title} selected",
        "new_user_bonus": first_language_ever,
        "language": language.title,
        "lp": lang_progress.lp,
        "stage_name": current_stage["name"],
        "stage_icon": current_stage["icon"],
        "next_stage_name": next_stage["name"] if next_stage else "MAX",
        "next_stage_lp": next_stage_lp,
        "progress_percent": progress_percent,
        "blueprints": profile.blueprints
    })


@login_required
def add_lp(request):
    """Add LP to user's active language"""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    lang_name = request.POST.get("language")
    lp_to_add = int(request.POST.get("lp", 0))

    lang_progress = UserLanguageProgress.objects.filter(user=request.user, title=lang_name).first()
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
def store(request):
    profile = request.user.userprofile

    items = StoreItem.objects.filter(active=True)

    return render(request, "store.html", {
        "profile": profile,
        "items": items,
    })


@require_POST
@login_required
def buy_item(request, item_id):
    profile = request.user.userprofile

    item = get_object_or_404(
        StoreItem,
        id=item_id,
        active=True
    )

    if profile.lumber < item.price:
        return JsonResponse({
            "success": False,
            "error": "Not enough lumber."
        })

    # spend lumber
    profile.lumber -= item.price

    # dynamically reward profile field
    current_value = getattr(profile, item.reward_field, None)

    if current_value is None:
        return JsonResponse({
            "success": False,
            "error": "Invalid reward field."
        })

    setattr(
        profile,
        item.reward_field,
        current_value + item.reward_amount
    )

    profile.save()

    return JsonResponse({
        "success": True
    })


def load_lessons(request):
    language_id = request.GET.get("language_id")

    lessons = Lesson.objects.filter(
        module__language_id=language_id
    ).order_by("title")

    return JsonResponse([
        {"id": lesson.id, "title": lesson.title}
        for lesson in lessons
    ], safe=False)