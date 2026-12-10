from django.shortcuts import render, redirect

from .models import Post

#FLAWS
#FIXES

def home(request):
    return render(request, 'home.html')

def register(request):
    return render(request, 'register.html')

def login_view(request):
    return render(request, 'login.html')

def logout_view(request):
    return redirect('home')

def post_detail(request, pk):
    return render(request, 'post_detail.html')

def new_post(request):
    return render(request, 'post_form.html')

def edit_post(request, pk):
    return render(request, 'post_form.html')

def delete_post(request, pk):
    return redirect('home')
