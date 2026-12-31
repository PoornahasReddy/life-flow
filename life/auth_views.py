from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

class LoginRequiredMiddleware:
    PUBLIC_PREFIXES = ("/login/", "/signup/", "/logout/", "/static/", "/admin/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        user = getattr(request, "user", None)
        if (user is None or not user.is_authenticated) and not any(path.startswith(p) for p in self.PUBLIC_PREFIXES):
            return redirect(f"/login/?next={path}")
        return self.get_response(request)

def login_view(request):
    if request.user.is_authenticated:
        return redirect("/")
    error = ""
    email = ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        match = User.objects.filter(email__iexact=email).first() or User.objects.filter(username__iexact=email).first()
        user = authenticate(request, username=match.username, password=password) if match else None
        if user is not None:
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next") or "/"
            return redirect(next_url if next_url.startswith("/") else "/")
        if not match:
            error = "No account found with that email. Tap 'Create an account with email' below."
        else:
            error = "Wrong password. Please try again."
    return render(
        request,
        "life/auth.html",
        {"mode": "login", "error": error, "email": email, "next": request.GET.get("next", "/")},
    )

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("/")
    error = ""
    email = ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        if not email or "@" not in email:
            error = "Enter a valid email address."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif User.objects.filter(username__iexact=email).exists() or User.objects.filter(email__iexact=email).exists():
            error = "An account with that email already exists. Sign in instead."
        else:
            user = User.objects.create_user(username=email, email=email, password=password)
            login(request, user)
            return redirect("/")
    return render(request, "life/auth.html", {"mode": "signup", "error": error, "email": email})

def logout_view(request):
    logout(request)
    return redirect("/login/")
