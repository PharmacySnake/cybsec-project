from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Post

import sqlite3

#FLAWS
#FIXES

def home(request):
    query = request.GET.get('q', '')

    if query:
        with sqlite3.connect(settings.DATABASES['default']['NAME']) as conn:
            cursor = conn.cursor()
            sql = "SELECT id, title, content, author_id, created_at FROM blog_post WHERE title LIKE'%%%s%%'" % query
            cursor.execute(sql)
            rows = cursor.fetchall()

        posts = [
            {'id': r[0], 'title': r[1], 'content': r[2], 'author_id': r[3], 'created_at': r[4]}
        for r in rows
        ]
    else:
        posts = Post.objects.order_by('-created_at')

    return render(request, 'home.html', {'posts': posts, 'query': query})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            response = redirect('home')

    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, 'post_detail.html', {'post': post})

@login_required
def new_post(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            Post.objects.create(author=request.user, title=title, content=content)
            return redirect('home')
    return render(request, 'post_form.html')

def edit_post(request, pk):
    return render(request, 'post_form.html')

def delete_post(request, pk):
    return redirect('home')
