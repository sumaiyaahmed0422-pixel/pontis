from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from ..models import Question
import random, json

# ============================================================
# VOCABULARY POOLS
# ============================================================
# These functions return the raw vocabulary used to build
# multiple-choice questions.
#
# Each item is stored as:
#   (spanish_word, english_meaning)
# ============================================================

def get_numbers_pool():
    return [
        ("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"),
        ("cinco", "five"), ("seis", "six"), ("siete", "seven"), ("ocho", "eight"),
        ("nueve", "nine"), ("diez", "ten"), ("once", "eleven"), ("doce", "twelve"),
        ("trece", "thirteen"), ("catorce", "fourteen"), ("quince", "fifteen"),
        ("dieciséis", "sixteen"), ("diecisiete", "seventeen"), ("dieciocho", "eighteen"),
        ("diecinueve", "nineteen"), ("veinte", "twenty"), ("treinta", "thirty"),
        ("cuarenta", "forty"), ("cincuenta", "fifty"), ("sesenta", "sixty"),
        ("setenta", "seventy"), ("ochenta", "eighty"), ("noventa", "ninety"),
        ("cien", "one hundred"),
    ]


def get_animals_pool():
    return [
        ("perro", "dog"), ("gato", "cat"), ("pájaro", "bird"), ("pez", "fish"),
        ("caballo", "horse"), ("vaca", "cow"), ("cerdo", "pig"), ("oveja", "sheep"),
        ("conejo", "rabbit"), ("ratón", "mouse"), ("tigre", "tiger"), ("león", "lion"),
        ("oso", "bear"), ("mono", "monkey"), ("elefante", "elephant"), ("jirafa", "giraffe"),
        ("cebra", "zebra"), ("lobo", "wolf"), ("zorro", "fox"), ("tortuga", "turtle"),
    ]


def get_greetings_pool():
    return [
        ("hola", "hello"), ("buenos días", "good morning"), ("buenas tardes", "good afternoon"),
        ("buenas noches", "good evening"), ("adiós", "goodbye"), ("hasta luego", "see you later"),
        ("mucho gusto", "nice to meet you"), ("¿cómo estás?", "how are you?"),
        ("muy bien", "very well"), ("por favor", "please"), ("gracias", "thank you"),
        ("de nada", "you're welcome"), ("lo siento", "i'm sorry"), ("perdón", "excuse me"),
    ]


def get_places_pool():
    return [
        ("casa", "house"), ("escuela", "school"), ("hospital", "hospital"),
        ("biblioteca", "library"), ("parque", "park"), ("playa", "beach"),
        ("tienda", "store"), ("restaurante", "restaurant"), ("aeropuerto", "airport"),
        ("estación", "station"), ("ciudad", "city"), ("pueblo", "town"),
        ("banco", "bank"), ("museo", "museum"), ("hotel", "hotel"),
        ("oficina", "office"), ("universidad", "university"), ("farmacia", "pharmacy"),
        ("supermercado", "supermarket"), ("puente", "bridge"),
    ]


# ============================================================
# SENTENCE BANK
# ============================================================
# Sentence questions are stored by difficulty because they are
# more sensitive to grammar and meaning than single-word vocab.
# ============================================================

def get_sentence_bank():
    return {
        1: [
            {
                "prompt": "How do you say 'I am a student' in Spanish?",
                "choices": ["Yo soy estudiante.", "Yo es estudiante.", "Yo estoy estudiante.", "Yo eres estudiante."],
                "correct": "Yo soy estudiante.",
                "explanation": "The correct sentence is 'Yo soy estudiante.'",
            },
            {
                "prompt": "How do you say 'Good morning' in Spanish?",
                "choices": ["Buenos días.", "Buenas noches.", "Hasta luego.", "Por favor."],
                "correct": "Buenos días.",
                "explanation": "'Buenos días' means 'Good morning.'",
            },
        ],
        2: [
            {
                "prompt": "Which sentence means 'I like music'?",
                "choices": ["Me gusta la música.", "Yo gusta música.", "Gusto la música.", "Me gustan música."],
                "correct": "Me gusta la música.",
                "explanation": "'Me gusta la música.' means 'I like music.'",
            },
            {
                "prompt": "How do you say 'We are in the park'?",
                "choices": ["Estamos en el parque.", "Somos en el parque.", "Está en el parque.", "Están en parque."],
                "correct": "Estamos en el parque.",
                "explanation": "'Estamos en el parque.' is the correct sentence.",
            },
        ],
        3: [
            {
                "prompt": "Which sentence means 'Where is the bathroom?'",
                "choices": ["¿Dónde está el baño?", "¿Qué está el baño?", "¿Cuándo es el baño?", "¿Cómo está baño?"],
                "correct": "¿Dónde está el baño?",
                "explanation": "'¿Dónde está el baño?' means 'Where is the bathroom?'",
            },
            {
                "prompt": "How do you say 'I have two dogs' in Spanish?",
                "choices": ["Tengo dos perros.", "Soy dos perros.", "Hay dos perros yo.", "Tengo perro dos."],
                "correct": "Tengo dos perros.",
                "explanation": "'Tengo dos perros.' means 'I have two dogs.'",
            },
        ],
        4: [
            {
                "prompt": "Which sentence means 'I want to buy food'?",
                "choices": ["Quiero comprar comida.", "Quiero comprado comida.", "Yo querer comida comprar.", "Quiero compra comidas."],
                "correct": "Quiero comprar comida.",
                "explanation": "'Quiero comprar comida.' means 'I want to buy food.'",
            },
            {
                "prompt": "How do you say 'The children are happy'?",
                "choices": ["Los niños están felices.", "Los niños son felices ahora.", "Los niños está felices.", "Niños los felices estáns."],
                "correct": "Los niños están felices.",
                "explanation": "The correct sentence is 'Los niños están felices.'",
            },
        ],
        5: [
            {
                "prompt": "Which sentence means 'If it rains, we will stay home'?",
                "choices": ["Si llueve, nos quedaremos en casa.", "Si lluvia, nos quedar casa.", "Si llueve, estamos casa ayer.", "Si llover, nos casa."],
                "correct": "Si llueve, nos quedaremos en casa.",
                "explanation": "This is the correct future-style sentence.",
            },
            {
                "prompt": "How do you say 'My brother works at the hospital'?",
                "choices": ["Mi hermano trabaja en el hospital.", "Mi hermano trabaja al hospital.", "Mi hermano trabajo en hospitales.", "Mi hermana trabaja en el hospital."],
                "correct": "Mi hermano trabaja en el hospital.",
                "explanation": "'Mi hermano trabaja en el hospital.' is correct.",
            },
        ],
        6: [
            {
                "prompt": "How do you say 'Although I am tired, I want to continue'?",
                "choices": ["Aunque estoy cansado, quiero continuar.", "Aunque soy cansado, quiero continuo.", "Estoy cansado aunque quiero continuaré.", "Aunque cansado, quiero continuando."],
                "correct": "Aunque estoy cansado, quiero continuar.",
                "explanation": "This is the correct complete sentence.",
            },
            {
                "prompt": "Which sentence means 'We have visited that museum twice'?",
                "choices": ["Hemos visitado ese museo dos veces.", "Visitamos ese museo dos vez.", "Hemos visitar ese museo dos veces.", "Somos visitado ese museo dos veces."],
                "correct": "Hemos visitado ese museo dos veces.",
                "explanation": "This sentence correctly uses the present perfect form.",
            },
        ],
        7: [
            {
                "prompt": "Which sentence means 'If I had more time, I would travel more'?",
                "choices": ["Si tuviera más tiempo, viajaría más.", "Si tengo más tiempo, viajé más.", "Si tendría más tiempo, viajará más.", "Si tuve más tiempo, viajaría más."],
                "correct": "Si tuviera más tiempo, viajaría más.",
                "explanation": "This is the correct conditional sentence.",
            },
            {
                "prompt": "How do you say 'I doubt that they know the answer'?",
                "choices": ["Dudo que sepan la respuesta.", "Dudo que saben la respuesta.", "Dudo ellos saben respuesta.", "Dudo que sabían la respuesta."],
                "correct": "Dudo que sepan la respuesta.",
                "explanation": "This uses the correct structure after 'Dudo que...'",
            },
        ],
        8: [
            {
                "prompt": "How do you say 'By the time we arrived, the store had already closed'?",
                "choices": ["Para cuando llegamos, la tienda ya había cerrado.", "Cuando llegamos, la tienda cerró ya mañana.", "Para llegamos, la tienda estaba cierre.", "La tienda había cerrar cuando llegamos."],
                "correct": "Para cuando llegamos, la tienda ya había cerrado.",
                "explanation": "This is the correct advanced past construction.",
            },
            {
                "prompt": "Which sentence means 'Had I known, I would have helped you'?",
                "choices": ["De haberlo sabido, te habría ayudado.", "Si lo supe, te ayudaría.", "Haber sabido, te ayudé.", "Lo sabía, te habría ayuda."],
                "correct": "De haberlo sabido, te habría ayudado.",
                "explanation": "This is the correct advanced conditional expression.",
            },
        ],
    }


def slice_pool_for_difficulty(pool, difficulty):
    """
    Use a larger portion of a vocabulary pool as difficulty
    increases.
    """
    size_map = {
        1: 6,
        2: 8,
        3: 10,
        4: 12,
        5: 14,
        6: 16,
        7: 18,
        8: len(pool),
    }
    return pool[:size_map[difficulty]]


def make_multiple_choice(correct_answer, pool, rng):
    """
    Build a shuffled list of four answers:
    - one correct answer
    - three wrong answers
    """
    wrong_answers = [item for item in pool if item != correct_answer]
    choices = rng.sample(wrong_answers, 3)
    choices.append(correct_answer)
    rng.shuffle(choices)
    return choices


def build_question_bank():
    """
    Build the starter set of 100 Spanish questions.

    Difficulty becomes harder because:
    - vocabulary pools get larger
    - harder levels use more reverse translation
    - sentence questions become more advanced
    """
    rng = random.Random(2026)

    topics = ["numbers", "animals", "greetings", "places", "sentences"]

    target_per_level = {
        1: 13,
        2: 13,
        3: 13,
        4: 13,
        5: 12,
        6: 12,
        7: 12,
        8: 12,
    }

    numbers = get_numbers_pool()
    animals = get_animals_pool()
    greetings = get_greetings_pool()
    places = get_places_pool()
    sentence_bank = get_sentence_bank()

    bank = []
    used_signatures = set()

    for difficulty in range(1, 9):
        created_for_level = 0

        while created_for_level < target_per_level[difficulty]:
            topic = rng.choice(topics)

            if topic == "numbers":
                pool = slice_pool_for_difficulty(numbers, difficulty)
                spanish_word, english_word = rng.choice(pool)

                if difficulty <= 2:
                    prompt = f"What is the Spanish word for '{english_word}'?"
                    correct = spanish_word
                    choice_pool = [item[0] for item in pool]
                    explanation = f"The Spanish word for '{english_word}' is '{spanish_word}'."
                else:
                    prompt = f"What number does the Spanish word '{spanish_word}' represent?"
                    correct = english_word
                    choice_pool = [item[1] for item in pool]
                    explanation = f"'{spanish_word}' means '{english_word}'."

                choices = make_multiple_choice(correct, choice_pool, rng)

            elif topic == "animals":
                pool = slice_pool_for_difficulty(animals, difficulty)
                spanish_word, english_word = rng.choice(pool)

                if difficulty <= 3:
                    prompt = f"What is the Spanish word for '{english_word}'?"
                    correct = spanish_word
                    choice_pool = [item[0] for item in pool]
                    explanation = f"The Spanish word for '{english_word}' is '{spanish_word}'."
                else:
                    prompt = f"What does '{spanish_word}' mean in English?"
                    correct = english_word
                    choice_pool = [item[1] for item in pool]
                    explanation = f"'{spanish_word}' means '{english_word}' in English."

                choices = make_multiple_choice(correct, choice_pool, rng)

            elif topic == "greetings":
                pool = slice_pool_for_difficulty(greetings, difficulty)
                spanish_word, english_word = rng.choice(pool)

                if difficulty <= 3:
                    prompt = f"How do you say '{english_word}' in Spanish?"
                    correct = spanish_word
                    choice_pool = [item[0] for item in pool]
                    explanation = f"The correct Spanish phrase is '{spanish_word}'."
                else:
                    prompt = f"What does '{spanish_word}' mean in English?"
                    correct = english_word
                    choice_pool = [item[1] for item in pool]
                    explanation = f"'{spanish_word}' means '{english_word}'."

                choices = make_multiple_choice(correct, choice_pool, rng)

            elif topic == "places":
                pool = slice_pool_for_difficulty(places, difficulty)
                spanish_word, english_word = rng.choice(pool)

                if difficulty <= 3:
                    prompt = f"What is the Spanish word for '{english_word}'?"
                    correct = spanish_word
                    choice_pool = [item[0] for item in pool]
                    explanation = f"The Spanish word for '{english_word}' is '{spanish_word}'."
                else:
                    prompt = f"What does '{spanish_word}' mean in English?"
                    correct = english_word
                    choice_pool = [item[1] for item in pool]
                    explanation = f"'{spanish_word}' means '{english_word}'."

                choices = make_multiple_choice(correct, choice_pool, rng)

            else:
                sentence_question = rng.choice(sentence_bank[difficulty])
                prompt = sentence_question["prompt"]
                choices = sentence_question["choices"]
                correct = sentence_question["correct"]
                explanation = sentence_question["explanation"]

            signature = (difficulty, topic, prompt)
            if signature in used_signatures:
                continue

            used_signatures.add(signature)

            bank.append({
                "topic": topic,
                "difficulty": difficulty,
                "prompt": prompt,
                "choice_a": choices[0],
                "choice_b": choices[1],
                "choice_c": choices[2],
                "choice_d": choices[3],
                "correct_answer": correct,
                "explanation": explanation,
                "is_active": True,
            })

            created_for_level += 1

    return bank


def seed_questions_if_needed():
    """
    Create the starter 100-question bank only if the Question
    table is currently empty.
    """
    if Question.objects.exists():
        return

    question_bank = build_question_bank()

    questions_to_create = []
    for item in question_bank:
        questions_to_create.append(
            Question(
                topic=item["topic"],
                difficulty=item["difficulty"],
                prompt=item["prompt"],
                choice_a=item["choice_a"],
                choice_b=item["choice_b"],
                choice_c=item["choice_c"],
                choice_d=item["choice_d"],
                correct_answer=item["correct_answer"],
                explanation=item["explanation"],
                is_active=item["is_active"],
            )
        )

    Question.objects.bulk_create(questions_to_create)


# ============================================================
# GAME VIEW
# ============================================================
def game(request):
    """
    Main Spanish game view.

    This view:
    - ensures starter questions exist
    - initializes session progress
    - checks answers
    - awards LP
    - unlocks harder difficulties
    - selects one random question for the current difficulty
    """
    # --------------------------------------------------------
    # TEMPORARY DEBUG TEST
    # --------------------------------------------------------
    # If you ever need to prove that Django is actually using
    # this exact file, uncomment the next line, refresh /game/,
    # and see whether the message appears in the browser.
    #
    # return HttpResponse("NEW GAME VIEW IS RUNNING")
    # --------------------------------------------------------

    seed_questions_if_needed()

    if "current_difficulty" not in request.session:
        request.session["current_difficulty"] = 1

    if "correct_in_level" not in request.session:
        request.session["correct_in_level"] = 0

    if "total_correct" not in request.session:
        request.session["total_correct"] = 0

    if "total_answered" not in request.session:
        request.session["total_answered"] = 0

    if "lp" not in request.session:
        request.session["lp"] = 0

    feedback = None
    explanation = None
    unlocked_message = None

    if request.method == "POST":
        question_id = request.POST.get("question_id")
        selected_answer = request.POST.get("answer")

        try:
            answered_question = Question.objects.get(id=question_id)
        except Question.DoesNotExist:
            return redirect("game")

        request.session["total_answered"] += 1

        if selected_answer == answered_question.correct_answer:
            request.session["total_correct"] += 1
            request.session["correct_in_level"] += 1
            request.session["lp"] += answered_question.difficulty * 10

            feedback = "Correct!"
            explanation = answered_question.explanation

            if request.session["correct_in_level"] >= 5:
                if request.session["current_difficulty"] < 8:
                    request.session["current_difficulty"] += 1
                    request.session["correct_in_level"] = 0
                    unlocked_message = f"You unlocked difficulty {request.session['current_difficulty']}!"
        else:
            feedback = f"Incorrect. The correct answer was: {answered_question.correct_answer}"
            explanation = answered_question.explanation

    current_difficulty = request.session["current_difficulty"]
    
    question = (
        Question.objects
        .filter(lesson_id=lesson_id, scope="lesson")
        .order_by("?")
        .first()
    )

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
    }

    return render(request, "game.html", context)


def reset_game(request):
    """
    Reset all game-related session progress.
    """
    request.session["current_difficulty"] = 1
    request.session["correct_in_level"] = 0
    request.session["total_correct"] = 0
    request.session["total_answered"] = 0
    request.session["lp"] = 0
    return redirect("game")


def progress(request):
    """
    Render the progress page.

    LP stage system:
    - 0 to 1999 LP   = Egg
    - 2000 to 4999   = Caterpillar
    - 5000 to 7999   = Cocoon
    - 8000 and up    = Butterfly
    """
    lp = request.session.get("lp", 0)

    if lp < 2000:
        stage = "Egg"
    elif lp < 5000:
        stage = "Caterpillar"
    elif lp < 8000:
        stage = "Cocoon"
    else:
        stage = "Butterfly"

    context = {
        "lp": lp,
        "stage": stage,
        "current_difficulty": request.session.get("current_difficulty", 1),
    }

    return render(request, "progress.html", context)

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

        game_score = request.session.get("game_score", 0)

        if correct:
            game_score += question.points

        request.session["game_score"] = game_score
        request.session.modified = True

        return JsonResponse({
            "correct": correct,
            "message": "Answer received",
            "explanation": question.explanation,
            "points": points_earned,
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)

def end_game(request):
    total_score = request.session.get("game_score", 0)

    profile = request.user.userprofile
    profile.lumber += total_score
    profile.save()

    # clear session score
    request.session["game_score"] = 0

    return JsonResponse({
        "final_score": total_score,
        "lp": profile.lumber
    })
