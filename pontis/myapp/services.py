from django.db import transaction
from .models import (
    UserProfile,
    UserLanguageProgress,
    Flashcard,
    Question,
    QuestionChoice,
    Language,
    Module,
    Lesson,
)
import random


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


# ============================================================
# PORTUGUESE SEED DATA
# Matches Spanish admin lesson counts:
# Numbers 37, Animals 30, Colors 30, Places 30,
# Grocery 30, Relations 30, Career 30,
# Greetings 15, Proverbs 16, Introductions 30.
#
# Format:
# front = Portuguese
# back  = English
# ============================================================

def get_extra_language_seed_data():
    return {
        "Portuguese": {
            "Vocabulary - PT": {
                "Numbers": [
                    ("Um", "One"),
                    ("Dois", "Two"),
                    ("Três", "Three"),
                    ("Quatro", "Four"),
                    ("Cinco", "Five"),
                    ("Seis", "Six"),
                    ("Sete", "Seven"),
                    ("Oito", "Eight"),
                    ("Nove", "Nine"),
                    ("Dez", "Ten"),
                    ("Onze", "Eleven"),
                    ("Doze", "Twelve"),
                    ("Treze", "Thirteen"),
                    ("Quatorze", "Fourteen"),
                    ("Quinze", "Fifteen"),
                    ("Dezesseis", "Sixteen"),
                    ("Dezessete", "Seventeen"),
                    ("Dezoito", "Eighteen"),
                    ("Dezenove", "Nineteen"),
                    ("Vinte", "Twenty"),
                    ("Vinte e um", "Twenty-one"),
                    ("Vinte e dois", "Twenty-two"),
                    ("Vinte e três", "Twenty-three"),
                    ("Vinte e quatro", "Twenty-four"),
                    ("Vinte e cinco", "Twenty-five"),
                    ("Vinte e seis", "Twenty-six"),
                    ("Vinte e sete", "Twenty-seven"),
                    ("Vinte e oito", "Twenty-eight"),
                    ("Vinte e nove", "Twenty-nine"),
                    ("Trinta", "Thirty"),
                    ("Quarenta", "Forty"),
                    ("Cinquenta", "Fifty"),
                    ("Sessenta", "Sixty"),
                    ("Setenta", "Seventy"),
                    ("Oitenta", "Eighty"),
                    ("Noventa", "Ninety"),
                    ("Cem", "One Hundred"),
                ],
                "Animals": [
                    ("Cachorro", "Dog"),
                    ("Gato", "Cat"),
                    ("Pássaro", "Bird"),
                    ("Peixe", "Fish"),
                    ("Cavalo", "Horse"),
                    ("Vaca", "Cow"),
                    ("Porco", "Pig"),
                    ("Ovelha", "Sheep"),
                    ("Coelho", "Rabbit"),
                    ("Rato", "Mouse"),
                    ("Tigre", "Tiger"),
                    ("Leão", "Lion"),
                    ("Urso", "Bear"),
                    ("Macaco", "Monkey"),
                    ("Elefante", "Elephant"),
                    ("Girafa", "Giraffe"),
                    ("Zebra", "Zebra"),
                    ("Lobo", "Wolf"),
                    ("Raposa", "Fox"),
                    ("Tartaruga", "Turtle"),
                    ("Sapo", "Frog"),
                    ("Cobra", "Snake"),
                    ("Golfinho", "Dolphin"),
                    ("Baleia", "Whale"),
                    ("Tubarão", "Shark"),
                    ("Frango", "Chicken"),
                    ("Pato", "Duck"),
                    ("Águia", "Eagle"),
                    ("Borboleta", "Butterfly"),
                    ("Abelha", "Bee"),
                ],
                "Colors": [
                    ("Vermelho", "Red"),
                    ("Azul", "Blue"),
                    ("Verde", "Green"),
                    ("Amarelo", "Yellow"),
                    ("Preto", "Black"),
                    ("Branco", "White"),
                    ("Cinza", "Grey"),
                    ("Marrom", "Brown"),
                    ("Laranja", "Orange"),
                    ("Rosa", "Pink"),
                    ("Roxo", "Purple"),
                    ("Dourado", "Gold"),
                    ("Prateado", "Silver"),
                    ("Bege", "Beige"),
                    ("Turquesa", "Turquoise"),
                    ("Violeta", "Violet"),
                    ("Azul-celeste", "Sky Blue"),
                    ("Creme", "Cream"),
                    ("Lilás", "Lilac"),
                    ("Oliva", "Olive"),
                    ("Carmesim", "Crimson"),
                    ("Bordô", "Maroon"),
                    ("Índigo", "Indigo"),
                    ("Lavanda", "Lavender"),
                    ("Bronze", "Bronze"),
                    ("Coral", "Coral"),
                    ("Cáqui", "Khaki"),
                    ("Mostarda", "Mustard"),
                    ("Esmeralda", "Emerald"),
                    ("Azul-escuro", "Deep Blue"),
                ],
                "Places": [
                    ("Casa", "House"),
                    ("Escola", "School"),
                    ("Hospital", "Hospital"),
                    ("Biblioteca", "Library"),
                    ("Parque", "Park"),
                    ("Praia", "Beach"),
                    ("Loja", "Store"),
                    ("Restaurante", "Restaurant"),
                    ("Aeroporto", "Airport"),
                    ("Estação", "Station"),
                    ("Cidade", "City"),
                    ("Vila", "Town"),
                    ("Banco", "Bank"),
                    ("Museu", "Museum"),
                    ("Hotel", "Hotel"),
                    ("Escritório", "Office"),
                    ("Universidade", "University"),
                    ("Farmácia", "Pharmacy"),
                    ("Supermercado", "Supermarket"),
                    ("Ponte", "Bridge"),
                    ("Igreja", "Church"),
                    ("Mercado", "Market"),
                    ("Cinema", "Movie theater"),
                    ("Teatro", "Theater"),
                    ("Academia", "Gym"),
                    ("Padaria", "Bakery"),
                    ("Cafeteria", "Cafe"),
                    ("Posto de gasolina", "Gas station"),
                    ("Praça", "Plaza"),
                    ("Rua", "Street"),
                ],
                "Grocery": [
                    ("Maçã", "Apple"),
                    ("Banana", "Banana"),
                    ("Laranja", "Orange"),
                    ("Uva", "Grape"),
                    ("Morango", "Strawberry"),
                    ("Cenoura", "Carrot"),
                    ("Tomate", "Tomato"),
                    ("Alface", "Lettuce"),
                    ("Cebola", "Onion"),
                    ("Batata", "Potato"),
                    ("Pão", "Bread"),
                    ("Leite", "Milk"),
                    ("Queijo", "Cheese"),
                    ("Ovo", "Egg"),
                    ("Arroz", "Rice"),
                    ("Feijão", "Beans"),
                    ("Frango", "Chicken"),
                    ("Carne", "Meat"),
                    ("Peixe", "Fish"),
                    ("Água", "Water"),
                    ("Suco", "Juice"),
                    ("Café", "Coffee"),
                    ("Açúcar", "Sugar"),
                    ("Sal", "Salt"),
                    ("Óleo", "Oil"),
                    ("Manteiga", "Butter"),
                    ("Iogurte", "Yogurt"),
                    ("Cereal", "Cereal"),
                    ("Biscoitos", "Cookies"),
                    ("Sorvete", "Ice cream"),
                ],
                "Relations": [
                    ("Mãe", "Mother"),
                    ("Pai", "Father"),
                    ("Irmã", "Sister"),
                    ("Irmão", "Brother"),
                    ("Avó", "Grandmother"),
                    ("Avô", "Grandfather"),
                    ("Tia", "Aunt"),
                    ("Tio", "Uncle"),
                    ("Prima", "Female cousin"),
                    ("Primo", "Male cousin"),
                    ("Sobrinha", "Niece"),
                    ("Sobrinho", "Nephew"),
                    ("Filha", "Daughter"),
                    ("Filho", "Son"),
                    ("Esposa", "Wife"),
                    ("Esposo", "Husband"),
                    ("Namorada", "Girlfriend"),
                    ("Namorado", "Boyfriend"),
                    ("Amiga", "Female friend"),
                    ("Amigo", "Male friend"),
                    ("Vizinha", "Female neighbor"),
                    ("Vizinho", "Male neighbor"),
                    ("Colega de classe", "Female classmate"),
                    ("Colega de classe", "Male classmate"),
                    ("Chefa", "Female boss"),
                    ("Chefe", "Male boss"),
                    ("Sogra", "Mother-in-law"),
                    ("Sogro", "Father-in-law"),
                    ("Cunhada", "Sister-in-law"),
                    ("Cunhado", "Brother-in-law"),
                ],
                "Career": [
                    ("Médico", "Doctor"),
                    ("Enfermeira", "Nurse"),
                    ("Professor", "Teacher"),
                    ("Engenheiro", "Engineer"),
                    ("Advogado", "Lawyer"),
                    ("Policial", "Police officer"),
                    ("Bombeiro", "Firefighter"),
                    ("Cozinheiro", "Cook"),
                    ("Padeiro", "Baker"),
                    ("Fazendeiro", "Farmer"),
                    ("Piloto", "Pilot"),
                    ("Dentista", "Dentist"),
                    ("Arquiteto", "Architect"),
                    ("Mecânico", "Mechanic"),
                    ("Eletricista", "Electrician"),
                    ("Carpinteiro", "Carpenter"),
                    ("Garçom", "Waiter"),
                    ("Secretária", "Secretary"),
                    ("Contador", "Accountant"),
                    ("Programador", "Programmer"),
                    ("Jornalista", "Journalist"),
                    ("Artista", "Artist"),
                    ("Músico", "Musician"),
                    ("Ator", "Actor"),
                    ("Cientista", "Scientist"),
                    ("Veterinário", "Veterinarian"),
                    ("Tradutor", "Translator"),
                    ("Gerente", "Manager"),
                    ("Designer", "Designer"),
                    ("Fotógrafo", "Photographer"),
                ],
            },
            "Phrases - PT": {
                "Greetings": [
                    ("Olá", "Hello"),
                    ("Bom dia", "Good Morning"),
                    ("Boa tarde", "Good Afternoon"),
                    ("Boa noite", "Good Evening"),
                    ("Adeus", "Goodbye"),
                    ("Até logo", "See You Later"),
                    ("Muito prazer", "Nice to Meet You"),
                    ("Como você está?", "How are You?"),
                    ("Muito bem", "Very Well"),
                    ("Por favor", "Please"),
                    ("Obrigado", "Thank You"),
                    ("De nada", "You're Welcome"),
                    ("Sinto muito", "I'm Sorry"),
                    ("Com licença", "Excuse Me"),
                    ("Tenha um bom dia", "Have a good day"),
                ],
                "Proverbs": [
                    ("A morte é igual para todos", "Death is equal"),
                    ("Antes tarde do que nunca", "Better late than never"),
                    ("Tempo é ouro", "Time is gold"),
                    ("Em tempos ruins, mantenha uma boa atitude", "Put on a brave face in bad times"),
                    ("Não há mal que não traga algum bem", "Every cloud has a silver lining"),
                    ("Pouco a pouco se vai longe", "Little by little one goes far"),
                    ("A prática leva à perfeição", "Practice makes perfect"),
                    ("O hábito não faz o monge", "Clothes do not make the man"),
                    ("Deus ajuda quem cedo madruga", "God helps the early riser"),
                    ("Mais sabe o diabo por velho do que por diabo", "Wisdom comes with age"),
                    ("Não deixe para amanhã o que você pode fazer hoje", "Do not leave for tomorrow what you can do today"),
                    ("Diga-me com quem andas e direi quem és", "Tell me who you walk with and I will tell you who you are"),
                    ("O que os olhos não veem, o coração não sente", "Out of sight, out of mind"),
                    ("Em boca fechada não entra mosca", "Silence avoids trouble"),
                    ("Depois da tempestade vem a calmaria", "After the storm comes calm"),
                    ("Querer é poder", "Where there is a will there is a way"),
                ],
            },
            "Sentences - PT": {
                "Introductions": [
                    ("Meu nome é Ana.", "My name is Ana."),
                    ("Meu nome é Carlos.", "My name is Carlos."),
                    ("Eu sou estudante.", "I am a student."),
                    ("Eu sou do Texas.", "I am from Texas."),
                    ("Tenho vinte anos.", "I am twenty years old."),
                    ("Eu moro em Round Rock.", "I live in Round Rock."),
                    ("Prazer em conhecer você.", "Nice to meet you."),
                    ("Meu idioma favorito é o espanhol.", "My favorite language is Spanish."),
                    ("Eu estudo na universidade.", "I study at the university."),
                    ("Eu trabalho em um escritório.", "I work in an office."),
                    ("Eu gosto de aprender idiomas.", "I like learning languages."),
                    ("Tenho dois irmãos.", "I have two brothers."),
                    ("Minha família é muito gentil.", "My family is very kind."),
                    ("Eu adoro ouvir música.", "I love listening to music."),
                    ("Eu jogo videogames no meu tempo livre.", "I play video games in my free time."),
                    ("Eu quero viajar para a Espanha algum dia.", "I want to travel to Spain someday."),
                    ("Eu gosto de ler livros.", "I like to read books."),
                    ("Minha comida favorita é pizza.", "My favorite food is pizza."),
                    ("Eu tenho um cachorro pequeno.", "I have a small dog."),
                    ("Estou feliz por estar aqui.", "I am happy to be here."),
                    ("Hoje eu quero praticar espanhol.", "Today I want to practice Spanish."),
                    ("Eu sou uma pessoa calma.", "I am a calm person."),
                    ("Eu gosto de ajudar meus amigos.", "I like helping my friends."),
                    ("Minha cor favorita é azul.", "My favorite color is blue."),
                    ("Eu moro com minha família.", "I live with my family."),
                    ("Meu aniversário é em julho.", "My birthday is in July."),
                    ("Eu quero melhorar meu vocabulário.", "I want to improve my vocabulary."),
                    ("Tenho interesse em tecnologia.", "I am interested in technology."),
                    ("Eu estudo todos os dias.", "I study every day."),
                    ("Espero falar espanhol com confiança.", "I hope to speak Spanish confidently."),
                ],
            },
        },
    }

# ============================================================
# QUESTION GENERATION
# ============================================================

def generate_mcq(card, scope="lesson"):
    if scope == "lesson":
        scope_filter = {"lesson": card.lesson}
    elif scope == "module":
        scope_filter = {"lesson__module": card.lesson.module}
    else:
        raise ValueError("Invalid scope")

    wrong_answers = list(
        Flashcard.objects
        .filter(**scope_filter)
        .exclude(id=card.id)
        .values_list("back", flat=True)
        .distinct()
    )

    random.shuffle(wrong_answers)
    wrong_answers = wrong_answers[:3]

    choices = list(dict.fromkeys(wrong_answers + [card.back]))

    while len(choices) < 4:
        choices.append(f"Option {len(choices) + 1}")

    random.shuffle(choices)

    with transaction.atomic():
        question, created = Question.objects.get_or_create(
            type="mcq",
            scope=scope,
            flashcard=card,
            defaults={
                "lesson": card.lesson if scope == "lesson" else None,
                "module": card.lesson.module if scope == "module" else None,
                "prompt": f"What does '{card.front}' mean?",
                "points": 10,
            }
        )

        if created:
            QuestionChoice.objects.bulk_create([
                QuestionChoice(
                    question=question,
                    text=choice,
                    is_correct=(choice == card.back)
                )
                for choice in choices
            ])

    return question


def generate_tf(card, scope="lesson"):
    fake = (
        Flashcard.objects
        .filter(lesson=card.lesson)
        .exclude(id=card.id)
        .first()
    )

    if not fake:
        return generate_mcq(card, scope)

    is_true = random.choice([True, False])

    if is_true:
        prompt = f"'{card.front}' means '{card.back}'. True or False?"
        correct_answer = True
    else:
        prompt = f"'{card.front}' means '{fake.back}'. True or False?"
        correct_answer = False

    with transaction.atomic():
        question, created = Question.objects.get_or_create(
            type="tf",
            scope=scope,
            flashcard=card,
            defaults={
                "lesson": card.lesson if scope == "lesson" else None,
                "module": card.lesson.module if scope == "module" else None,
                "prompt": prompt,
                "points": 5,
            }
        )

        if created:
            QuestionChoice.objects.bulk_create([
                QuestionChoice(question=question, text="True", is_correct=correct_answer),
                QuestionChoice(question=question, text="False", is_correct=not correct_answer),
            ])

    return question


# ============================================================
# SEEDING
# ============================================================

@transaction.atomic
def ensure_all_seed_data():
    seed_data = get_extra_language_seed_data()

    for language_title, modules in seed_data.items():
        language, _ = Language.objects.get_or_create(title=language_title)

        for module_order, (module_title, lessons) in enumerate(modules.items(), start=1):
            module, _ = Module.objects.get_or_create(
                language=language,
                order=module_order,
                defaults={"title": module_title}
            )

            module.title = module_title
            module.save()

            for lesson_order, (lesson_title, cards) in enumerate(lessons.items(), start=1):
                lesson, _ = Lesson.objects.get_or_create(
                    module=module,
                    order=lesson_order,
                    defaults={"title": lesson_title}
                )

                lesson.title = lesson_title
                lesson.save()

                existing_cards = list(lesson.flashcards.all().order_by("order"))
                should_rebuild = len(existing_cards) != len(cards)

                if not should_rebuild:
                    for old_card, desired in zip(existing_cards, cards):
                        if old_card.front != desired[0] or old_card.back != desired[1]:
                            should_rebuild = True
                            break

                if should_rebuild:
                    lesson.flashcards.all().delete()

                    for card_order, (front, back) in enumerate(cards, start=1):
                        Flashcard.objects.create(
                            lesson=lesson,
                            order=card_order,
                            front=front,
                            back=back,
                        )

                for card in lesson.flashcards.all():
                    generate_mcq(card, scope="lesson")
                    generate_tf(card, scope="lesson")
