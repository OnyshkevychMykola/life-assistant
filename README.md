# Life Assistant AI

AI-асистент для збереження та пошуку побутових і подружніх ситуацій на основі вашого особистого досвіду.

## Швидкий старт

### 1. Налаштування змінних середовища

```bash
cp .env.example .env
# Відредагуйте .env і вкажіть свій OpenAI API key
```

### 2. Запуск бази даних

```bash
docker compose up -d
```

### 3. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# або: source .venv/bin/activate (Linux/Mac)

pip install -r requirements.txt

# Застосування міграцій
alembic upgrade head

# Запуск сервера
uvicorn app.main:app --reload
```

API доступний за адресою: http://localhost:8000
Документація: http://localhost:8000/docs

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Інтерфейс доступний за адресою: http://localhost:5173

## Архітектура

- **Backend**: FastAPI + SQLAlchemy + Alembic
- **AI**: OpenAI `text-embedding-3-small` + `gpt-4o-mini`
- **Database**: PostgreSQL 16 + pgvector
- **Frontend**: React + TypeScript + Vite

## Функціональність

- Додавання ситуацій вручну через форму
- Завантаження ситуацій через файли (PDF, CSV, TXT)
- Векторний пошук схожих ситуацій
- AI-синтез порад на основі минулого досвіду
- Перегляд та видалення збережених ситуацій
