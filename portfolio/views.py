from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from django.contrib.auth.models import User

from .models import Profile, Project, ContactMessage


def home(request):
    profile = Profile.objects.first()
    projects = Project.objects.all().order_by('-created_at')
    return render(request, 'home.html', {
        'profile': profile,
        'projects': projects
    })


def projects_list(request):
    projects = Project.objects.all().order_by('-created_at')
    return render(request, 'projects.html', {'projects': projects})


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, 'project_detail.html', {'project': project})


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')

        ContactMessage.objects.create(
            name=name,
            email=email,
            message=message
        )

        send_mail(
            subject=f"New Portfolio Message from {name}",
            message=f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[settings.EMAIL_HOST_USER],
            fail_silently=True,
        )

        send_mail(
            subject="Thank you for contacting Aditya Raj",
            message=f"""Hi {name},

Thank you for reaching out through my portfolio website.

I will get back to you soon.

Best regards,
Aditya Raj
""",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            fail_silently=True,
        )

        return redirect('home')

    return render(request, 'contact.html')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if not username or not password1 or not password2:
            messages.error(request, "All fields required")
            return redirect('signup')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        user = User.objects.create_user(username=username, password=password1)
        login(request, user)
        return redirect('dashboard')

    return render(request, 'signup.html')




def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    projects = Project.objects.all().order_by('-created_at')
    messages_list = ContactMessage.objects.all().order_by('-id')
    return render(request, 'dashboard.html', {
        'projects': projects,
        'messages': messages_list
    })


# ----------- PROJECT CRUD -----------

@login_required
def add_project(request):
    if request.method == 'POST':
        Project.objects.create(
            title=request.POST.get('title'),
            slug=slugify(request.POST.get('title')),
            description=request.POST.get('description'),
            tech_stack=request.POST.get('tech_stack'),
            github=request.POST.get('github'),
            live_link=request.POST.get('live_link'),
            image=request.FILES.get('image')
        )
        return redirect('dashboard')

    return render(request, 'add_project.html')


@login_required
def edit_project(request, slug):
    project = get_object_or_404(Project, slug=slug)

    if request.method == 'POST':
        project.title = request.POST.get('title')
        project.description = request.POST.get('description')
        project.tech_stack = request.POST.get('tech_stack')
        project.github = request.POST.get('github')
        project.live_link = request.POST.get('live_link')

        if request.FILES.get('image'):
            project.image = request.FILES.get('image')

        project.slug = slugify(project.title)
        project.save()
        return redirect('dashboard')

    return render(request, 'edit_project.html', {'project': project})


@login_required
def delete_project(request, slug):
    project = get_object_or_404(Project, slug=slug)
    project.delete()
    return redirect('dashboard')