# 🏠 GharSewa — Online Home Service Platform

GharSewa is a Django-based platform connecting customers with home service providers. Discover, search, book and manage home services from the comfort of your home.

## 🌐 Live Demo

[Explore GharSewa](https://mk7.pythonanywhere.com/)

## ✨ Features

### Customer
- Registration, login and authentication.
- Browse and search services by name, provider and location.
- Book and cancel services online.
- Manage personal profiles.
- Interact with the AI-powered support assistant.

### Service Provider
- Dedicated registration and login.
- Create, read, update and delete services.
- Manage service listings and profiles.

### Administrator
- Separate administrative dashboard.
- Review customers and service providers.
- Manage service listings through CRUD operations.
- Maintain platform functionality.

### AI Assistant
- Google Gemini integration for natural conversation.
- English, Nepali and Romanized Nepali support through AI.
- GharSewa-specific bilingual knowledge base.
- Service discovery and booking guidance.
- Local FAQ fallback when AI is unavailable.
- Basic sensitive-information filtering.
- Floating chatbot interface and environment-based API configuration.

### User Interface
- Modern, responsive Bootstrap-based interface.
- Role-specific functionality and service search.

## 💻 Technology Stack

| Category | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Django |
| Database | SQLite |
| AI | Google Gemini API, Google GenAI SDK |
| Configuration | Python-dotenv |
| Authentication | Django Authentication |
| Testing | Django Test Framework, Coverage.py |
| Version control | Git, GitHub |
| Hosting | PythonAnywhere |

## 📁 Project Structure

```text
GharSewa/
├── GharSewa/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── home/
├── chatbot/
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   ├── knowledge_base.json
│   ├── static/
│   └── templates/
├── static/
├── templates/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Manoz7/GharSewa.git
cd GharSewa
```

Navigate to the directory containing `manage.py`. Ensure Python, pip and Git are installed.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

If chatbot dependencies are not already included:

```bash
python -m pip install google-genai python-dotenv
```

### 4. Configure environment variables

Create a `.env` file alongside `manage.py`:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Obtain an API key from [Google AI Studio](https://aistudio.google.com/apikey). Select a model available to your API project; free-tier eligibility and quotas vary. Without credentials, the chatbot uses its local FAQ fallback.

Never commit `.env` or API credentials to GitHub.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

- Application: http://127.0.0.1:8000/
- Django Admin (if enabled): http://127.0.0.1:8000/admin/

## 🧪 Testing

```bash
python manage.py test
python manage.py test home
python manage.py test chatbot
```

### Code Coverage

```bash
python -m pip install coverage
coverage run --source=home,chatbot manage.py test
coverage report -m
coverage html
```

Open `htmlcov/index.html` for the detailed report.

## 🤖 AI Assistant Architecture

```mermaid
flowchart TD
    A[Customer message] --> B[Django chatbot backend]
    B --> C[Input validation]
    C --> D[Gemini AI and knowledge base]
    D -->|Success| F[Customer response]
    D -->|Unavailable| E[Local FAQ or fallback]
    E --> F
```

The assistant is designed to provide natural responses grounded in GharSewa information without inventing prices, availability or business policies. Live AI responses depend on valid credentials, model availability and API quota.

## 🔐 Security

- Django authentication, password validation and CSRF middleware.
- Environment-based Gemini credentials.
- Basic chatbot sensitive-information filtering.

Before production deployment, rotate any exposed Django secret key, store secrets in environment variables, disable debug mode, configure allowed hosts and review Django deployment security settings.

## 🗺️ Future Roadmap

- [ ] Multi-turn AI conversation memory.
- [ ] Dynamic database-powered service recommendations.
- [ ] Retrieval-Augmented Generation (RAG).
- [ ] Chatbot feedback and AI-specific quota management.
- [ ] Personalized service recommendations.
- [ ] Real-time booking notifications.
- [ ] Online payment integration.
- [ ] Advanced administrative analytics.
- [ ] PostgreSQL production database support.
- [ ] Docker deployment and GitHub Actions CI/CD.
- [ ] Progressive Web App support.
- [ ] Improved automated test coverage.

## 🤝 Contributing

Contributions, suggestions and feedback are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push your branch: `git push origin feature/your-feature`.
5. Open a pull request.

## 🐛 Issues and Feedback

[Report an issue or suggest a feature](https://github.com/Manoz7/GharSewa/issues).

## 👨‍💻 Developer

**Manoj Khanal**

- GitHub: [@Manoz7](https://github.com/Manoz7)
- Email: [manojkhanal936@gmail.com](mailto:manojkhanal936@gmail.com)
- Live demo: [GharSewa](https://mk7.pythonanywhere.com/)

## ⭐ Support

If you find this project useful, consider giving the repository a star on GitHub. Your feedback and contributions are greatly appreciated.

---

**GharSewa — Connecting Homes with Services.**

Built with Python, Django and Google Gemini AI.
