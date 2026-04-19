from django.db import transaction
from .models import (
    UserProfile,
    UserLanguageProgress,
    Language,
    Module,
    Lesson,
    Flashcard,
    Question,
)


def select_first_language(user, language_name):
    """
    Called when a new user selects their first language.
    Grants 500 LP and sets this language as active.
    Deducts 1 blueprint from the user.
    """
    if UserLanguageProgress.objects.filter(user=user).exists():
        raise ValueError("User already has a language selected.")

    language = Language.objects.get(title=language_name)

    progress = UserLanguageProgress.objects.create(
        user=user,
        language=language,
        lp=500,
        active=True
    )

    profile = UserProfile.objects.get(user=user)
    if profile.blueprints > 0:
        profile.blueprints -= 1
        profile.save()

    return progress


def get_spanish_seed_data():
    numbers = [
        ("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"),
        ("cinco", "five"), ("seis", "six"), ("siete", "seven"), ("ocho", "eight"),
        ("nueve", "nine"), ("diez", "ten"), ("once", "eleven"), ("doce", "twelve"),
        ("trece", "thirteen"), ("catorce", "fourteen"), ("quince", "fifteen"),
        ("dieciséis", "sixteen"), ("diecisiete", "seventeen"), ("dieciocho", "eighteen"),
        ("diecinueve", "nineteen"), ("veinte", "twenty"), ("veintiuno", "twenty-one"),
        ("veintidós", "twenty-two"), ("veintitrés", "twenty-three"), ("veinticuatro", "twenty-four"),
        ("veinticinco", "twenty-five"), ("veintiséis", "twenty-six"), ("veintisiete", "twenty-seven"),
        ("veintiocho", "twenty-eight"), ("veintinueve", "twenty-nine"), ("treinta", "thirty"),
    ]

    animals = [
        ("perro", "dog"), ("gato", "cat"), ("pájaro", "bird"), ("pez", "fish"),
        ("caballo", "horse"), ("vaca", "cow"), ("cerdo", "pig"), ("oveja", "sheep"),
        ("conejo", "rabbit"), ("ratón", "mouse"), ("tigre", "tiger"), ("león", "lion"),
        ("oso", "bear"), ("mono", "monkey"), ("elefante", "elephant"), ("jirafa", "giraffe"),
        ("cebra", "zebra"), ("lobo", "wolf"), ("zorro", "fox"), ("tortuga", "turtle"),
        ("rana", "frog"), ("serpiente", "snake"), ("delfín", "dolphin"), ("ballena", "whale"),
        ("tiburón", "shark"), ("pollo", "chicken"), ("pato", "duck"), ("águila", "eagle"),
        ("mariposa", "butterfly"), ("abeja", "bee"),
    ]

    places = [
        ("casa", "house"), ("escuela", "school"), ("hospital", "hospital"), ("biblioteca", "library"),
        ("parque", "park"), ("playa", "beach"), ("tienda", "store"), ("restaurante", "restaurant"),
        ("aeropuerto", "airport"), ("estación", "station"), ("ciudad", "city"), ("pueblo", "town"),
        ("banco", "bank"), ("museo", "museum"), ("hotel", "hotel"), ("oficina", "office"),
        ("universidad", "university"), ("farmacia", "pharmacy"), ("supermercado", "supermarket"),
        ("puente", "bridge"), ("iglesia", "church"), ("mercado", "market"), ("cine", "movie theater"),
        ("teatro", "theater"), ("gimnasio", "gym"), ("panadería", "bakery"), ("cafetería", "cafe"),
        ("gasolinera", "gas station"), ("plaza", "plaza"), ("calle", "street"),
    ]

    colors = [
        ("rojo", "red"), ("azul", "blue"), ("verde", "green"), ("amarillo", "yellow"),
        ("negro", "black"), ("blanco", "white"), ("gris", "gray"), ("marrón", "brown"),
        ("naranja", "orange"), ("rosa", "pink"), ("morado", "purple"), ("dorado", "gold"),
        ("plateado", "silver"), ("beige", "beige"), ("turquesa", "turquoise"), ("violeta", "violet"),
        ("celeste", "sky blue"), ("crema", "cream"), ("lila", "lilac"), ("oliva", "olive"),
        ("carmesí", "crimson"), ("granate", "maroon"), ("índigo", "indigo"), ("lavanda", "lavender"),
        ("bronce", "bronze"), ("coral", "coral"), ("caqui", "khaki"), ("mostaza", "mustard"),
        ("esmeralda", "emerald"), ("turquí", "deep blue"),
    ]

    grocery = [
        ("manzana", "apple"), ("banana", "banana"), ("naranja", "orange"), ("uva", "grape"),
        ("fresa", "strawberry"), ("zanahoria", "carrot"), ("tomate", "tomato"), ("lechuga", "lettuce"),
        ("cebolla", "onion"), ("papa", "potato"), ("pan", "bread"), ("leche", "milk"),
        ("queso", "cheese"), ("huevo", "egg"), ("arroz", "rice"), ("frijoles", "beans"),
        ("pollo", "chicken"), ("carne", "meat"), ("pescado", "fish"), ("agua", "water"),
        ("jugo", "juice"), ("café", "coffee"), ("azúcar", "sugar"), ("sal", "salt"),
        ("aceite", "oil"), ("mantequilla", "butter"), ("yogur", "yogurt"), ("cereal", "cereal"),
        ("galletas", "cookies"), ("helado", "ice cream"),
    ]

    relations = [
        ("madre", "mother"), ("padre", "father"), ("hermana", "sister"), ("hermano", "brother"),
        ("abuela", "grandmother"), ("abuelo", "grandfather"), ("tía", "aunt"), ("tío", "uncle"),
        ("prima", "female cousin"), ("primo", "male cousin"), ("sobrina", "niece"), ("sobrino", "nephew"),
        ("hija", "daughter"), ("hijo", "son"), ("esposa", "wife"), ("esposo", "husband"),
        ("novia", "girlfriend"), ("novio", "boyfriend"), ("amiga", "female friend"), ("amigo", "male friend"),
        ("vecina", "female neighbor"), ("vecino", "male neighbor"), ("compañera", "female classmate"),
        ("compañero", "male classmate"), ("jefa", "female boss"), ("jefe", "male boss"),
        ("suegra", "mother-in-law"), ("suegro", "father-in-law"), ("cuñada", "sister-in-law"),
        ("cuñado", "brother-in-law"),
    ]

    career = [
        ("doctor", "doctor"), ("enfermera", "nurse"), ("maestro", "teacher"), ("ingeniero", "engineer"),
        ("abogado", "lawyer"), ("policía", "police officer"), ("bombero", "firefighter"), ("cocinero", "cook"),
        ("panadero", "baker"), ("granjero", "farmer"), ("piloto", "pilot"), ("dentista", "dentist"),
        ("arquitecto", "architect"), ("mecánico", "mechanic"), ("electricista", "electrician"),
        ("carpintero", "carpenter"), ("mesero", "waiter"), ("secretaria", "secretary"),
        ("contador", "accountant"), ("programador", "programmer"), ("periodista", "journalist"),
        ("artista", "artist"), ("músico", "musician"), ("actor", "actor"), ("científico", "scientist"),
        ("veterinario", "veterinarian"), ("traductor", "translator"), ("gerente", "manager"),
        ("diseñador", "designer"), ("fotógrafo", "photographer"),
    ]

    greetings = [
        ("hola", "hello"), ("buenos días", "good morning"), ("buenas tardes", "good afternoon"),
        ("buenas noches", "good evening"), ("adiós", "goodbye"), ("hasta luego", "see you later"),
        ("mucho gusto", "nice to meet you"), ("¿cómo estás?", "how are you?"), ("muy bien", "very well"),
        ("por favor", "please"), ("gracias", "thank you"), ("de nada", "you're welcome"),
        ("lo siento", "i'm sorry"), ("perdón", "excuse me"), ("que tengas un buen día", "have a good day"),
    ]

    proverbs = [
        ("más vale tarde que nunca", "better late than never"),
        ("el tiempo es oro", "time is gold"),
        ("al mal tiempo, buena cara", "put on a brave face in bad times"),
        ("no hay mal que por bien no venga", "every cloud has a silver lining"),
        ("poco a poco se va lejos", "little by little one goes far"),
        ("la práctica hace al maestro", "practice makes perfect"),
        ("el hábito no hace al monje", "clothes do not make the man"),
        ("a quien madruga, Dios le ayuda", "God helps the early riser"),
        ("más sabe el diablo por viejo que por diablo", "wisdom comes with age"),
        ("no dejes para mañana lo que puedes hacer hoy", "do not leave for tomorrow what you can do today"),
        ("dime con quién andas y te diré quién eres", "tell me who you walk with and I will tell you who you are"),
        ("ojos que no ven, corazón que no siente", "out of sight, out of mind"),
        ("en boca cerrada no entran moscas", "silence avoids trouble"),
        ("después de la tormenta viene la calma", "after the storm comes calm"),
        ("querer es poder", "where there is a will there is a way"),
    ]

    introductions = [
        ("Me llamo Ana.", "My name is Ana."),
        ("Me llamo Carlos.", "My name is Carlos."),
        ("Yo soy estudiante.", "I am a student."),
        ("Soy de Texas.", "I am from Texas."),
        ("Tengo veinte años.", "I am twenty years old."),
        ("Vivo en Round Rock.", "I live in Round Rock."),
        ("Mucho gusto en conocerte.", "Nice to meet you."),
        ("Mi idioma favorito es el español.", "My favorite language is Spanish."),
        ("Estudio en la universidad.", "I study at the university."),
        ("Trabajo en una oficina.", "I work in an office."),
        ("Me gusta aprender idiomas.", "I like learning languages."),
        ("Tengo dos hermanos.", "I have two brothers."),
        ("Mi familia es muy amable.", "My family is very kind."),
        ("Me encanta escuchar música.", "I love listening to music."),
        ("Juego videojuegos en mi tiempo libre.", "I play video games in my free time."),
        ("Quiero viajar a España algún día.", "I want to travel to Spain someday."),
        ("Me gusta leer libros.", "I like to read books."),
        ("Mi comida favorita es la pizza.", "My favorite food is pizza."),
        ("Tengo un perro pequeño.", "I have a small dog."),
        ("Estoy feliz de estar aquí.", "I am happy to be here."),
        ("Hoy quiero practicar español.", "Today I want to practice Spanish."),
        ("Soy una persona tranquila.", "I am a calm person."),
        ("Me gusta ayudar a mis amigos.", "I like helping my friends."),
        ("Mi color favorito es el azul.", "My favorite color is blue."),
        ("Vivo con mi familia.", "I live with my family."),
        ("Mi cumpleaños es en julio.", "My birthday is in July."),
        ("Quiero mejorar mi vocabulario.", "I want to improve my vocabulary."),
        ("Me interesa la tecnología.", "I am interested in technology."),
        ("Estudio todos los días.", "I study every day."),
        ("Espero hablar español con confianza.", "I hope to speak Spanish confidently."),
    ]

    return {
        "language": {
            "title": "Spanish",
            "slug": "spanish",
        },
        "modules": [
            {
                "title": "Core Vocabulary 1",
                "description": "Starter vocabulary themes.",
                "order": 1,
                "lessons": [
                    {"title": "Numbers", "summary": "Numbers 1 to 30.", "topic": "numbers", "cards": numbers},
                    {"title": "Animals", "summary": "Thirty animal words.", "topic": "animals", "cards": animals},
                    {"title": "Places", "summary": "Thirty place words.", "topic": "places", "cards": places},
                    {"title": "Colors", "summary": "Thirty color words.", "topic": "colors", "cards": colors},
                ],
            },
            {
                "title": "Core Vocabulary 2",
                "description": "Everyday vocabulary themes.",
                "order": 2,
                "lessons": [
                    {"title": "Grocery List", "summary": "Thirty grocery words.", "topic": "grocery", "cards": grocery},
                    {"title": "Relations", "summary": "Thirty family and relationship words.", "topic": "relations", "cards": relations},
                    {"title": "Career", "summary": "Thirty career words.", "topic": "career", "cards": career},
                ],
            },
            {
                "title": "Phrases",
                "description": "Useful phrases and proverbs.",
                "order": 3,
                "lessons": [
                    {"title": "Greetings", "summary": "Fifteen greeting phrases.", "topic": "greetings", "cards": greetings},
                    {"title": "Proverbs", "summary": "Fifteen common proverbs.", "topic": "proverbs", "cards": proverbs},
                ],
            },
            {
                "title": "Introductions",
                "description": "Thirty introduction sentences.",
                "order": 4,
                "lessons": [
                    {"title": "Introduction Sentences", "summary": "Simple introductory sentences.", "topic": "sentences", "cards": introductions},
                ],
            },
        ]
    }


def difficulty_from_position(index, total):
    if total <= 0:
        return 1
    difficulty = ((index * 8) // total) + 1
    return max(1, min(8, difficulty))


def build_question_from_card(topic, front, back, index, all_cards):
    total = len(all_cards)
    difficulty = difficulty_from_position(index, total)

    if index % 2 == 0:
        label = "sentence" if topic == "sentences" else "phrase" if topic in ["greetings", "proverbs"] else "word"
        prompt = f"What is the Spanish {label} for '{back}'?"
        correct_answer = front
        distractors = [card[0] for card in all_cards if card[0] != front]
        explanation = f"The correct Spanish answer for '{back}' is '{front}'."
    else:
        prompt = f"What does '{front}' mean in English?"
        correct_answer = back
        distractors = [card[1] for card in all_cards if card[1] != back]
        explanation = f"'{front}' means '{back}' in English."

    distinct = []
    for item in distractors:
        if item not in distinct:
            distinct.append(item)

    while len(distinct) < 3:
        distinct.append(f"Option {len(distinct) + 1}")

    choices = distinct[:3] + [correct_answer]

    rotations = index % 4
    for _ in range(rotations):
        choices = choices[1:] + choices[:1]

    return {
        "topic": topic,
        "difficulty": difficulty,
        "prompt": prompt,
        "choice_a": choices[0],
        "choice_b": choices[1],
        "choice_c": choices[2],
        "choice_d": choices[3],
        "correct_answer": correct_answer,
        "explanation": explanation,
        "is_active": True,
    }


@transaction.atomic
def ensure_spanish_seed_data():
    seed = get_spanish_seed_data()

    language, _ = Language.objects.get_or_create(
        title=seed["language"]["title"],
        defaults={
            "slug": seed["language"]["slug"],
            "is_active": True,
        }
    )

    if not language.slug:
        language.slug = seed["language"]["slug"]
        language.is_active = True
        language.save()

    expected_question_rows = []

    for module_seed in seed["modules"]:
        module, _ = Module.objects.get_or_create(
            language=language,
            title=module_seed["title"],
            defaults={
                "description": module_seed["description"],
                "order": module_seed["order"],
                "is_active": True,
            }
        )

        module.description = module_seed["description"]
        module.order = module_seed["order"]
        module.is_active = True
        module.save()

        for lesson_order, lesson_seed in enumerate(module_seed["lessons"], start=1):
            lesson, _ = Lesson.objects.get_or_create(
                module=module,
                title=lesson_seed["title"],
                defaults={
                    "summary": lesson_seed["summary"],
                    "difficulty": 1,
                    "order": lesson_order,
                    "is_active": True,
                }
            )

            lesson.summary = lesson_seed["summary"]
            lesson.order = lesson_order
            lesson.is_active = True
            lesson.save()

            desired_cards = lesson_seed["cards"]
            existing_cards = list(lesson.flashcards.all().order_by("order"))

            rebuild_cards = False
            if len(existing_cards) != len(desired_cards):
                rebuild_cards = True
            else:
                for old_card, desired in zip(existing_cards, desired_cards):
                    if old_card.front != desired[0] or old_card.back != desired[1]:
                        rebuild_cards = True
                        break

            if rebuild_cards:
                lesson.flashcards.all().delete()
                Flashcard.objects.bulk_create([
                    Flashcard(
                        lesson=lesson,
                        front=front,
                        back=back,
                        order=card_order,
                        is_active=True,
                    )
                    for card_order, (front, back) in enumerate(desired_cards, start=1)
                ])

            for idx, (front, back) in enumerate(desired_cards):
                expected_question_rows.append(
                    build_question_from_card(
                        topic=lesson_seed["topic"],
                        front=front,
                        back=back,
                        index=idx,
                        all_cards=desired_cards,
                    )
                )

    existing_questions = list(
        Question.objects.filter(is_active=True).order_by("topic", "difficulty", "id")
    )

    desired_sorted = sorted(
        expected_question_rows,
        key=lambda x: (x["topic"], x["difficulty"], x["prompt"])
    )

    rebuild_questions = len(existing_questions) != len(desired_sorted)

    if not rebuild_questions:
        for old_question, desired in zip(existing_questions, desired_sorted):
            if (
                old_question.topic != desired["topic"] or
                old_question.difficulty != desired["difficulty"] or
                old_question.prompt != desired["prompt"] or
                old_question.choice_a != desired["choice_a"] or
                old_question.choice_b != desired["choice_b"] or
                old_question.choice_c != desired["choice_c"] or
                old_question.choice_d != desired["choice_d"] or
                old_question.correct_answer != desired["correct_answer"] or
                old_question.explanation != desired["explanation"]
            ):
                rebuild_questions = True
                break

    if rebuild_questions:
        Question.objects.all().delete()
        Question.objects.bulk_create([
            Question(**row) for row in expected_question_rows
        ])

    return language