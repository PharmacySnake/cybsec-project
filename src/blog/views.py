import sqlite3, base64#, logging, secrets

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
#from django.core.cache import cache
from django.conf import settings
from .models import Post

# FLAW 1: Security logging and monitoring failure
# A logger isn't configured or used in this file. Failed logins and changes in content is not
# monitored. This allows brute-force attacks to go unnoticed and content deleteon to be untraceable.
#
# FIX 1: Implement a security logger to monitor events in the program
#security_logger = logging.getLogger('security')

def home(request):
    query = request.GET.get('q', '')

    if query:
        with sqlite3.connect(settings.DATABASES['default']['NAME']) as conn:
            cursor = conn.cursor()
            # FLAW 2: Injection
            # The additional search term is inserted into the SQL query string.
            # Example query: 
            #   ' AND 1=0 UNION SELECT id, password, username, 1, 1 FROM auth_user WHERE is_superuser=1 OR ' 
            # This lets the attacker read data from any table in the database, 
            # as long as the number of columns matches the five in the original query.
            # FIX 2: Use a parameterized query
            #cursor.execute(
            #    "SELECT id, title, content, author_id, created_at FROM blog_post WHERE title LIKE ?",
            #    ('%' + query + '%',)
            #)
            # Comment out the sql = ... row below for fix
            sql = "SELECT id, title, content, author_id, created_at FROM blog_post WHERE title LIKE '%%%s%%'" % query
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

        # FLAW 4: Identification and authentication failures
        # The amount of times a users password can be guessed is not limited.
        # This allows the unlimited use of brute-force methods to discover weak passwords.
        #
        # FIX 4: Failed attempts should be added up for each user and lock the account for
        # a period of time if the allowed amount of tries is exceeded.
        #attempts_key = f'login_attempts_{username}'
        #attempts = cache.get(attempts_key, 0)
        #if attempts >= 5:
        #    return render(request, 'login.html', {'error': 'Too many failed attempts. Try again later.'})
        
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # FIX 4
            #cache.delete(attempts_key)
            login(request, user)
            response = redirect('home')

            if remember_me:
                # FLAW 3: Cryptographic Failures
                # The "Remember me" cookie stores the username and password together encoded only
                # in Base64, which is not an encryption. The Base64 can be easily decoded and
                # then the vulnerable data can be retrieved.
                #
                # FIX 3: A password should never be stored in a cookie. Only a well encrypted token
                # should be stored in a cookie, which hash, containing the password etc. is stored
                # in the database.
                #import secrets, hashlib
                #raw_token = secrets.token_urlsafe(32)
                #response.set_cookie('remember_me', raw_token, max_age=24*3600, httponly=True)
                # Comment out the four rows below for fix
                token = base64.b64encode(
                f'{username}:{password}'.encode()
                ).decode()
                response.set_cookie('remember_me', token, max_age=24*3600)

            return response
        
        else:
            # FIX 4 continues     
            #from django.core.cache import cache
            #attempts += 1
            #cache.set(attempts_key, attempts, timeout=300)

            # FLAW 1 continues: not counting failed login attempts
            # FIX 1 continues: counting failed login attempts
            #security_logger.warning(
            #  'Failed login attempt for username=%s from %s',
            #  username, request.META.get('REMOTE_ADDR')
            #)
            return render(request, 'login.html', {'error': 'Invalid username or password'})
        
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


@login_required
def edit_post(request, pk):
    # FLAW 5: Broken access control (IDOR)
    # Any post can be edited by any user by just guessing the post's id in the URL. There is
    # no check if the post editor is its author. 
    #
    # FIX 5: The post should also be filtered by the author
    #post = get_object_or_404(Post, pk=pk, author=request.user)
    post = get_object_or_404(Post, pk=pk) # Comment out for fix
    
    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.save()
        
        return redirect('post_detail', pk=post.pk)
    
    return render(request, 'post_form.html', {'post': post})


@login_required
def delete_post(request, pk):
    # FLAW 5: Same flaw as in edit_post
    # FIX 5: The post should also be filtered by the author
    #post = get_object_or_404(Post, pk=pk, author=request.user)
    post = get_object_or_404(Post, pk=pk) # Comment out for fix
    post.delete()

    # FLAW 1 continues: Who deleted the post is not logged
    # FIX 1 continues: Log who deleted the post
    #security_logger.info('Post %s deleted by %s', pk, request.user)

    return redirect('home')
