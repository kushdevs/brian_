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

## 🌐 Live Demo Link:
   https://brian-res7.onrender.com/index.html
---

## 📥 Installation

If you're running it locally, follow these steps:

### 1. Clone the repository

```bash
git clone https://github.com/kushdevs/brian_.git
cd brian_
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

### 3. Open the app

Open `http://127.0.0.1:8000/` in your browser. FastAPI serves both the website and API.

## Deploy a full demo on Render

1. Sign in to Render and create a new **Blueprint** from `kushdevs/brian_`.
2. Render will read `render.yaml` and configure the web service.
3. Set `OPENAI_API_KEY` in the service's environment settings using a newly rotated key. Never put it in GitHub.
4. Deploy. Render will provide a URL ending in `onrender.com`; open that URL for the live demo.

The demo uses SQLite on Render's temporary filesystem, so accounts may be cleared when the free service restarts or redeploys. The free service may also take a little time to wake after being idle.

