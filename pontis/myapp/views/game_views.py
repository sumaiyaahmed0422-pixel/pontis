from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from ..models import Question
import random, json


def get_question(request):
    lesson_id = request.GET.get("lesson_id")
    module_id = request.GET.get("module_id")

    if lesson_id:
        question = (
            Question.objects
            .filter(lesson_id=lesson_id)
            .prefetch_related("choices")
            .order_by("?")
            .first()
        )

    elif module_id:
        question = (
            Question.objects
            .filter(module_id=module_id, scope="module")
            .prefetch_related("choices")
            .order_by("?")
            .first()
        )

    else:
        return JsonResponse({"error": "no lesson_id or module_id provided"}, status=400)

    if not question:
        return JsonResponse({"error": "No question found"}, status=404)

    return JsonResponse({
        "id": question.id,
        "prompt": question.prompt,
        "scope": question.scope,
        "points": question.points,
        "choices": [c.text for c in question.choices.all()]
    })

def submit_answer(request):
    if request.method == "POST":
        data = json.loads(request.body)

        question_id = data.get("question_id")
        selected_answer = data.get("selected_answer")

        try:
            question = Question.objects.get(id=question_id)
        except Question.DoesNotExist:
            return JsonResponse({"error": "Question not found"}, status=404)

        correct_choice = question.choices.filter(is_correct=True).first()

        if not correct_choice:
            return JsonResponse({"error": "No correct answer set"}, status=500)

        correct = (selected_answer == correct_choice.text)

        points_earned = question.points if correct else 0

#        game_score = request.session.get("game_score", 0)
#
#        if correct:
#           game_score += question.points
#
#        request.session["game_score"] = game_score
#        request.session.modified = True

        return JsonResponse({
            "correct": correct,
            "message": "Answer received",
            "explanation": question.explanation,
            "points": points_earned,
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)
