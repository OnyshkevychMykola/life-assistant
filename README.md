# Life Assistant AI

AI-асистент для збереження та пошуку побутових ситуацій на основі вашого особистого досвіду.
Векторний пошук + LangGraph-агент синтезують поради з минулих записів.

## Вимоги

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose

## Швидкий старт

### 1. Змінні середовища

```bash
cp .env.example .env
# Відредагуйте .env і вкажіть свій OpenAI API key
```

### 2. База даних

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
alembic upgrade head
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

- UI: http://localhost:5173

## Архітектура

| Шар | Технологія |
|-----|-----------|
| Backend | FastAPI + SQLAlchemy + Alembic |
| AI Agent | LangGraph + LangChain + OpenAI `gpt-4o-mini` |
| Embeddings | OpenAI `text-embedding-3-small` |
| Database | PostgreSQL 16 + pgvector |
| Frontend | React + TypeScript + Vite |

## Функціональність

- Додавання ситуацій вручну через форму
- Завантаження ситуацій через файли (PDF, CSV, TXT)
- Векторний пошук схожих ситуацій
- AI-синтез порад на основі минулого досвіду
- Перегляд та видалення збережених ситуацій
