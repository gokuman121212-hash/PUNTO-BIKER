import json
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import DatabaseError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST


@ensure_csrf_cookie
def index(request):
    return render(request, 'tienda/index.html')


def _serializar_usuario(user):
    rol = "admin" if (user.is_superuser or user.is_staff) else "cliente"
    nombre = user.get_full_name().strip() or user.username
    return {
        "id": user.id,
        "nombre": nombre,
        "email": user.email or user.username,
        "rol": rol,
    }


@require_GET
def api_sesion(request):
    if request.user.is_authenticated:
        return JsonResponse({"autenticado": True, "usuario": _serializar_usuario(request.user)})
    return JsonResponse({"autenticado": False, "usuario": None})


@require_POST
def api_registro(request):
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Solicitud JSON inv?lida."}, status=400)

    nombre = (data.get("nombre") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not nombre or not email or not password:
        return JsonResponse({"ok": False, "error": "Completa nombre, correo y contrase?a."}, status=400)
    if len(password) < 8:
        return JsonResponse({"ok": False, "error": "La contrase?a debe tener al menos 8 caracteres."}, status=400)

    try:
        if User.objects.filter(username__iexact=email).exists() or User.objects.filter(email__iexact=email).exists():
            return JsonResponse({"ok": False, "error": "Ese correo ya est? registrado. Inicia sesi?n."}, status=409)

        partes = nombre.split()
        first_name = partes[0]
        last_name = " ".join(partes[1:]) if len(partes) > 1 else ""

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        login(request, user)
        return JsonResponse({"ok": True, "usuario": _serializar_usuario(user)}, status=201)
    except DatabaseError:
        return JsonResponse(
            {"ok": False, "error": "Error de base de datos al registrar el usuario. Verifica las migraciones y conexi?n."},
            status=500,
        )


@require_POST
def api_login(request):
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Solicitud JSON inv?lida."}, status=400)

    identificador = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not identificador or not password:
        return JsonResponse({"ok": False, "error": "Ingresa tu correo y contrase?a."}, status=400)

    try:
        user = authenticate(request, username=identificador, password=password)
        if user is None:
            posible = User.objects.filter(email__iexact=identificador).first()
            if posible:
                user = authenticate(request, username=posible.username, password=password)

        if user is None:
            return JsonResponse({"ok": False, "error": "Credenciales incorrectas."}, status=401)
        if not user.is_active:
            return JsonResponse({"ok": False, "error": "La cuenta est? desactivada."}, status=403)

        login(request, user)
        return JsonResponse({"ok": True, "usuario": _serializar_usuario(user)})
    except DatabaseError:
        return JsonResponse(
            {"ok": False, "error": "Error de base de datos al iniciar sesi?n."},
            status=500,
        )


@require_POST
def api_logout(request):
    logout(request)
    return JsonResponse({"ok": True})
