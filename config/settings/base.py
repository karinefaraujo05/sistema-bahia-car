"""
Configurações comuns a todos os ambientes.

Tudo que varia entre máquina/produção vem de variáveis de ambiente (arquivo .env).
Nenhum segredo fica no código. Veja .env.example.
"""

from pathlib import Path

import environ

# config/settings/base.py -> config/settings -> config -> raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, []),
)

# Lê o arquivo .env da raiz, se existir (em produção as variáveis vêm do ambiente).
env_file = BASE_DIR / ".env"
if env_file.exists():
    env.read_env(env_file)

SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")

# URL do admin propositalmente não óbvia (só para o superusuário).
ADMIN_URL = env("ADMIN_URL", default="painel-interno/")


# Aplicativos
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
]

THIRD_PARTY_APPS = [
    "django_htmx",
    "simple_history",
]

LOCAL_APPS = [
    "core",
    "contas",
    "pessoas",
    "veiculos",
    "negocios",
    "contratos",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.middleware.EmpresaAtualMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "simple_history.middleware.HistoryRequestMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.pendencias",
                "core.context_processors.recursos",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Banco de dados (PostgreSQL via DATABASE_URL)
# CONN_MAX_AGE: reaproveita a mesma conexão por 10 min em vez de abrir uma nova
# a cada clique (o banco é o Neon, externo — abrir conexão toda hora deixa lento).
# CONN_HEALTH_CHECKS: antes de reusar, confere se a conexão ainda está viva
# (o Neon gratuito "dorme"; sem isso, a conexão velha daria erro).
DATABASES = {
    "default": env.db("DATABASE_URL"),
}
DATABASES["default"]["CONN_MAX_AGE"] = 600
DATABASES["default"]["CONN_HEALTH_CHECKS"] = True
DATABASES["default"]["ATOMIC_REQUESTS"] = False


# Usuário customizado (papéis administrador/vendedor)
AUTH_USER_MODEL = "contas.Usuario"

LOGIN_URL = "contas:entrar"
LOGIN_REDIRECT_URL = "inicio"
LOGOUT_REDIRECT_URL = "contas:entrar"


AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# E-mail — usado pelo fluxo "esqueci minha senha" (link de redefinição).
# Tudo vem do ambiente. Em produção, apontar para um SMTP (ex.: Gmail com senha de app).
# Em desenvolvimento, o dev.py sobrescreve para imprimir no console.
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
# Remetente dos e-mails. No Gmail, precisa ser o próprio endereço autenticado.
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="Bahia Car <nao-responder@bahiacar.com>")
# O link de redefinição vale por 3 horas (padrão do Django são 3 dias).
PASSWORD_RESET_TIMEOUT = 60 * 60 * 3


# Sessão longa no celular: o dono não precisa logar todo dia (90 dias).
SESSION_COOKIE_AGE = 60 * 60 * 24 * 90
# Não regrava a sessão no banco a cada clique (90 dias já é tempo de sobra).
# Isso tira uma escrita no banco de TODA página, deixando o sistema mais rápido.
SESSION_SAVE_EVERY_REQUEST = False


# Internacionalização (Brasil)
LANGUAGE_CODE = "pt-br"
TIME_ZONE = env("TIME_ZONE", default="America/Bahia")
USE_I18N = True
USE_TZ = True


# Arquivos estáticos e de mídia
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Limite padrão de upload de documento (20 MB), configurável.
TAMANHO_MAXIMO_UPLOAD_MB = env.int("TAMANHO_MAXIMO_UPLOAD_MB", default=20)

# Consulta de placa externa (API paga, opcional). Desligada por padrão ("none").
# Provedores suportados: none | apibrasil | simplesapi | credify (ver veiculos/consulta_placa.py).
CONSULTA_PLACA_PROVIDER = env("CONSULTA_PLACA_PROVIDER", default="none")
CONSULTA_PLACA_TOKEN = env("CONSULTA_PLACA_TOKEN", default="")
# Sobrescreve a URL base do provedor, se a API mudar de endereço (opcional).
CONSULTA_PLACA_URL = env("CONSULTA_PLACA_URL", default="")

# Ler documento por FOTO com IA (opcional). Desligado por padrão ("none").
# Provedores: none | claude. Com "claude", precisa da ANTHROPIC_API_KEY.
OCR_IA_PROVIDER = env("OCR_IA_PROVIDER", default="none")
ANTHROPIC_API_KEY = env("ANTHROPIC_API_KEY", default="")
# Modelo da IA: opus é mais preciso; claude-haiku-4-5 é ~5x mais barato.
OCR_IA_MODELO = env("OCR_IA_MODELO", default="claude-opus-4-8")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
