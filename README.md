# Bot de Atividades - Backend

Backend do Bot de Atividades, uma aplicação que utiliza inteligência artificial para criar atividades escolares. A geração é feita pela Gemini API, usando Function Calls para estruturar as questões.

As questões geradas são inseridas em um modelo predefinido de documento Word. O arquivo preenchido é enviado ao cliente na resposta, permitindo o download da atividade.

## Tecnologias

- Python 3.14.4
- Django 6.1.3
- Django REST Framework 3.18.3
- Google Gen AI SDK (`google-genai`) 3.6.1
- `docxtpl` 0.20.2 — preenche o modelo Word com as questões geradas
- `python-docx` 1.2.0
- Django REST Framework Simple JWT 5.5.1
- SQLite

As demais dependências e suas versões estão listadas em [requirements.txt](requirements.txt).

## Pré-requisitos

- Python 3 instalado
- `pip`

## Instalação

Na pasta do backend, crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Instale as migrações no banco SQLite:

```powershell
python manage.py migrate
```

## Executando o projeto

Inicie o servidor de desenvolvimento:

```powershell
python manage.py runserver
```

A aplicação ficará disponível em `http://127.0.0.1:8000/`.

Para acessar o painel administrativo:

```text
http://127.0.0.1:8000/admin/
```

Crie um superusuário com:

```powershell
python manage.py createsuperuser
```

## Estrutura do projeto

```text
Backend/
├── manage.py
├── requirements.txt
├── pytest.ini
├── db.sqlite3
├── setup/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── users/
│   ├── models.py
│   ├── serializers.py
│   ├── validators.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
└── activities/
    ├── agent/
    │   ├── agent_activity.py
    │   └── activity_prompt_v1.txt
    ├── templates/
    │   └── activity_template_1.docx
    ├── migrations/
    ├── tests/
    ├── models.py
    ├── serializers.py
    ├── validators.py
    ├── views.py
    └── urls.py
```