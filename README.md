# 🪄 Brian — Intelligent Content Creation Assistant

a

---

## 🚀 Features

- ✨ **Fast Content Generation** — Create compelling content in seconds.
- 🧠 **AI-Powered Writing** — Uses NLP to craft natural and engaging text.
- 📌 **Versatile Outputs** — Ideal for scripts, captions, stories, posts, and more.
- 🎨 **Clean UI** — Simple and intuitive design.
- 💡 **Boost Productivity** — Let AI handle the writing while you refine the ideas.

## 🧩 Tech Stack


- **Frontend:** HTML, CSS, JavaScript  
- **AI Backend:** OpenAI API / custom API  
- **Hosting:** is-a.dev / Vercel / Netlify  

---

## 📥 Installation

If you're running it locally, follow these steps:

### 1. Clone the repository

```bash
git clone https://github.com/AswinCreates/brian.git
cd brian
```

### 2. Start the backend

The signup and login pages need the FastAPI backend running at `http://127.0.0.1:8000`.
In a terminal, run:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Before starting the API, edit `backend/.env` and replace the example `JWT_SECRET` with a long random value. To use text generation, also set `OPENAI_API_KEY` to your OpenAI API key. Keep this key private and do not commit it. Then, from the `backend/` directory with the virtual environment active, run:

```bash
python -m uvicorn main:app --reload
```

Keep this terminal running while you use the site. The SQLite database is created in `backend/`.

### 3. Start the frontend

Open the project root with VS Code Live Server (or another static web server). Keep both the frontend and backend running; the frontend sends API requests to `127.0.0.1:8000`.

