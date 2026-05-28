# Pontis

Pontis is a language learning platform built with Django. It provides structured lessons, flashcards, quizzes, and progress tracking to help users learn languages through interactive practice.

---

## 👤 User Guide

### What Pontis offers
- Organized language lessons by topic (Numbers, Animals, Colors, etc.)
- Flashcards for vocabulary practice
- Interactive quizzes to test knowledge
- Progress tracking across lessons
- Simple, clean learning flow from lessons → practice → results

### How to use the platform
1. Sign up or log in
2. Select a language or lesson module
3. Study flashcards for new vocabulary
4. Take quizzes to test your understanding
5. Track your progress as you improve

---

## 🧑‍💻 Developer Guide

### Tech Stack
- Python 3.x
- Django 6.x
- SQLite (default development database)
- HTML, CSS, JavaScript (frontend templates)

### Setup Instructions

#### 1. Clone the repository
```bash
git clone <repo-url>
cd pontis
```

#### 2. Create a virtual environment
```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

#### 3. Install dependencies
```bash
pip install -r requirements.txt
```

#### 4. Run migrations
```bash
python manage.py migrate
```

#### 5. Create a superuser
```bash
python manage.py createsuperuser
```

#### 6. Run the server
```bash
python manage.py runserver
```

Then open:
```
http://127.0.0.1:8000/
```

---

### Project Structure (simplified)
```
pontis/
├── manage.py                          # Django's command-line utility
├── db.sqlite3                         # Local database (should be ignored in Git)
├── pontisproject/                     # Project configuration directory
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── myapp/                             # Main application logic
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   └── templates/
└── userauth/                          # Custom authentication & UI module
```

---

### Notes for Developers
- Admin panel is used to manage lessons, flashcards, and users
- Curriculum is stored in the database (not hardcoded)
- Flashcards and quizzes are generated from lesson data
- Keep `.env` and `db.sqlite3` out of version control

---

### Future Improvements
- Multi-language support expansion
- Locking lessons and quizzes
- User analytics dashboard
- Cloud deployment (Render / AWS / etc.)
```

---

### 🔑 Demo Admin Access (Development Only)

For quick testing and demo purposes, you can use the following shared admin account:

- **Username:** `Pontis_Admin`
- **Password:** `PontisAdmin123`

⚠️ Important:
- This account is for **local development and demos only**
- Do NOT use in production
- Change credentials before deployment
- Prefer creating individual superusers for long-term development
