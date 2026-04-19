from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from ..models import Question, UserLanguageProgress
from ..services import ensure_spanish_seed_data
import json


LESSON_TO_TOPIC = {
    "Numbers": "numbers",
    "Animals": "animals",
    "Places": "places",
    "Colors": "colors",
    "Grocery List": "grocery",
    "Relations": "relations",
    "Career": "career",
    "Greetings": "greetings",
    "Proverbs": "proverbs",
    "Introduction Sentences": "sentences",
}


@login_required
def game(request):
    ensure_spanish_seed_data()

    lesson_name = request.GET.get("lesson")
    selected_topic = LESSON_TO_TOPIC.get(lesson_name)

    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    if not active_lang:
        return redirect("select_language")

    if "current_difficulty" not in request.session:
        request.session["current_difficulty"] = 1
    if "correct_in_level" not in request.session:
        request.session["correct_in_level"] = 0
    if "total_correct" not in request.session:
        request.session["total_correct"] = 0
    if "total_answered" not in request.session:
        request.session["total_answered"] = 0
    if "lp" not in request.session:
        request.session["lp"] = active_lang.lp

    feedback = None
    explanation = None
    unlocked_message = None

    if request.method == "POST":
        question_id = request.POST.get("question_id")
        selected_answer = request.POST.get("answer")
        lesson_name = request.POST.get("lesson")
        selected_topic = LESSON_TO_TOPIC.get(lesson_name)

        try:
            answered_question = Question.objects.get(id=question_id, is_active=True)
        except Question.DoesNotExist:
            if lesson_name:
                return redirect(f"/game/?lesson={lesson_name}")
            return redirect("game")

        request.session["total_answered"] += 1

        if selected_answer == answered_question.correct_answer:
            request.session["total_correct"] += 1
            request.session["correct_in_level"] += 1

            earned_lp = answered_question.difficulty * 10
            request.session["lp"] += earned_lp

            active_lang.lp += earned_lp
            active_lang.save()

            feedback = "Correct!"
            explanation = answered_question.explanation

            if request.session["correct_in_level"] >= 5:
                if request.session["current_difficulty"] < 8:
                    request.session["current_difficulty"] += 1
                    request.session["correct_in_level"] = 0
                    unlocked_message = (
                        f"You unlocked difficulty "
                        f"{request.session['current_difficulty']}!"
                    )
        else:
            feedback = f"Incorrect. The correct answer was: {answered_question.correct_answer}"
            explanation = answered_question.explanation

    current_difficulty = request.session["current_difficulty"]

    question_queryset = Question.objects.filter(
        difficulty=current_difficulty,
        is_active=True
    )

    if selected_topic:
        question_queryset = question_queryset.filter(topic=selected_topic)

    question = question_queryset.order_by("?").first()

    context = {
        "question": question,
        "feedback": feedback,
        "explanation": explanation,
        "unlocked_message": unlocked_message,
        "current_difficulty": request.session["current_difficulty"],
        "correct_in_level": request.session["correct_in_level"],
        "total_correct": request.session["total_correct"],
        "total_answered": request.session["total_answered"],
        "lp": request.session["lp"],
        "selected_lesson": lesson_name,
        "selected_topic": selected_topic,
    }

    return render(request, "game.html", context)


@login_required
def reset_game(request):
    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    request.session["current_difficulty"] = 1
    request.session["correct_in_level"] = 0
    request.session["total_correct"] = 0
    request.session["total_answered"] = 0
    request.session["lp"] = active_lang.lp if active_lang else 0

    lesson_name = request.GET.get("lesson")
    if lesson_name:
        return redirect(f"/game/?lesson={lesson_name}")

    return redirect("game")


@login_required
def get_question(request):
    ensure_spanish_seed_data()

    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    if not active_lang:
        return JsonResponse({"error": "No active language selected"}, status=400)

    if "current_difficulty" not in request.session:
        request.session["current_difficulty"] = 1

    difficulty = request.session["current_difficulty"]
    topic = request.GET.get("topic")
    lesson_name = request.GET.get("lesson")

    if not topic and lesson_name:
        topic = LESSON_TO_TOPIC.get(lesson_name)

    queryset = Question.objects.filter(
        difficulty=difficulty,
        is_active=True
    )

    if topic:
        queryset = queryset.filter(topic=topic)

    question = queryset.order_by("?").first()

    if not question:
        return JsonResponse({"error": "No question found"}, status=404)

    return JsonResponse({
        "id": question.id,
        "prompt": question.prompt,
        "topic": question.topic,
        "difficulty": question.difficulty,
        "choices": [
            question.choice_a,
            question.choice_b,
            question.choice_c,
            question.choice_d,
        ]
    })


@login_required
def submit_answer(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=405)

    active_lang = (
        UserLanguageProgress.objects
        .select_related("language")
        .filter(user=request.user, active=True)
        .first()
    )

    if not active_lang:
        return JsonResponse({"error": "No active language selected"}, status=400)

    if "current_difficulty" not in request.session:
        request.session["current_difficulty"] = 1
    if "correct_in_level" not in request.session:
        request.session["correct_in_level"] = 0
    if "total_correct" not in request.session:
        request.session["total_correct"] = 0
    if "total_answered" not in request.session:
        request.session["total_answered"] = 0
    if "lp" not in request.session:
        request.session["lp"] = active_lang.lp

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    question_id = data.get("question_id")
    selected_answer = data.get("selected_answer")

    try:
        question = Question.objects.get(id=question_id, is_active=True)
    except Question.DoesNotExist:
        return JsonResponse({"error": "Question not found"}, status=404)

    request.session["total_answered"] += 1

    correct = selected_answer == question.correct_answer
    unlocked_message = None

    if correct:
        request.session["total_correct"] += 1
        request.session["correct_in_level"] += 1

        earned_lp = question.difficulty * 10
        request.session["lp"] += earned_lp

        active_lang.lp += earned_lp
        active_lang.save()

        if request.session["correct_in_level"] >= 5:
            if request.session["current_difficulty"] < 8:
                request.session["current_difficulty"] += 1
                request.session["correct_in_level"] = 0
                unlocked_message = (
                    f"You unlocked difficulty "
                    f"{request.session['current_difficulty']}!"
                )

    return JsonResponse({
        "correct": correct,
        "message": "Correct!" if correct else "Incorrect.",
        "correct_answer": question.correct_answer,
        "explanation": question.explanation,
        "topic": question.topic,
        "difficulty": question.difficulty,
        "current_difficulty": request.session["current_difficulty"],
        "correct_in_level": request.session["correct_in_level"],
        "total_correct": request.session["total_correct"],
        "total_answered": request.session["total_answered"],
        "lp": request.session["lp"],
        "unlocked_message": unlocked_message,
    })