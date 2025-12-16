#!/usr/bin/env python3
import os
import sys
import textwrap
from pathlib import Path

def create_project_structure():
    """Создает структуру проекта"""
    project_root = Path("stream_app")
    project_root.mkdir(exist_ok=True)
    
    # Структура папок
    folders = [
        "stream_project",
        "stream_app",
        "stream_app/templates",
        "stream_app/templates/streamer",
        "stream_app/static",
        "stream_app/static/css",
        "stream_app/static/js",
        "stream_app/static/img",
    ]
    
    for folder in folders:
        (project_root / folder).mkdir(parents=True, exist_ok=True)
    
    print("✅ Структура папок создана")
    return project_root

def write_file(path, content):
    """Записывает содержимое в файл"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')
    print(f"✅ Создан файл: {path}")

def generate_files(project_root):
    """Генерирует все файлы проекта"""
    
    # 1. requirements.txt
    write_file(project_root / "requirements.txt", """
Django==4.2
channels==4.1.0
channels-redis==4.1.0
opencv-python-headless==4.8.0.76
numpy==1.24.3
pillow==10.0.0
django-crispy-forms==2.0
crispy-bootstrap5==2023.10
websockets==11.0.3
python-telegram-bot==20.6
redis==5.0.1
daphne==4.0.0
    """)
    
    # 2. manage.py
    write_file(project_root / "manage.py", """
#!/usr/bin/env python
import os
import sys

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stream_project.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
    """)
    
    # 3. stream_project/__init__.py
    write_file(project_root / "stream_project/__init__.py", "")
    
    # 4. stream_project/settings.py
    write_file(project_root / "stream_project/settings.py", """
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-your-secret-key-here-change-in-production'

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'channels',
    'crispy_forms',
    'crispy_bootstrap5',
    'stream_app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'stream_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'stream_project.wsgi.application'
ASGI_APPLICATION = 'stream_project.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'stream_app/static']

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [("127.0.0.1", 6379)],
        },
    },
}

# Telegram Bot Settings
TELEGRAM_BOT_TOKEN = 'YOUR_TELEGRAM_BOT_TOKEN_HERE'
    """)
    
    # 5. stream_project/urls.py
    write_file(project_root / "stream_project/urls.py", """
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('stream_app.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    """)
    
    # 6. stream_project/asgi.py
    write_file(project_root / "stream_project/asgi.py", """
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import stream_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stream_project.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            stream_app.routing.websocket_urlpatterns
        )
    ),
})
    """)
    
    # 7. stream_app/__init__.py
    write_file(project_root / "stream_app/__init__.py", "")
    
    # 8. stream_app/models.py
    write_file(project_root / "stream_app/models.py", """
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class StreamerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='streamer_profile')
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    profile_image = models.ImageField(upload_to='streamers/', blank=True, null=True)
    current_stream_key = models.CharField(max_length=50, blank=True)
    is_live = models.BooleanField(default=False)
    last_stream_started = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return self.display_name

class WishlistItem(models.Model):
    streamer = models.ForeignKey(StreamerProfile, on_delete=models.CASCADE, related_name='wishlist_items')
    title = models.CharField(max_length=200)
    description = models.TextField()
    target_amount = models.DecimalField(max_digits=10, decimal_places=2)
    current_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    def progress_percentage(self):
        if self.target_amount <= 0:
            return 0
        return min(100, (float(self.current_amount) / float(self.target_amount)) * 100)
    
    def __str__(self):
        return f"{self.title} - {self.progress_percentage()}%"

class Donation(models.Model):
    wishlist_item = models.ForeignKey(WishlistItem, on_delete=models.CASCADE, related_name='donations')
    donor_name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    message = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    display_duration = models.IntegerField(default=10)
    
    def __str__(self):
        return f"{self.donor_name} - ${self.amount}"

class ChatMessage(models.Model):
    streamer = models.ForeignKey(StreamerProfile, on_delete=models.CASCADE, related_name='chat_messages')
    sender_name = models.CharField(max_length=100)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_system = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.sender_name}: {self.message[:50]}"
    """)
    
    # 9. stream_app/consumers.py
    write_file(project_root / "stream_app/consumers.py", """
import json
from channels.generic.websocket import AsyncJsonConsumer
from channels.db import database_sync_to_async
from .models import StreamerProfile, WishlistItem, Donation, ChatMessage
from django.utils import timezone

class StreamConsumer(AsyncJsonConsumer):
    async def connect(self):
        self.streamer_id = self.scope['url_route']['kwargs']['streamer_id']
        self.stream_group = f"stream_{self.streamer_id}"
        self.chat_group = f"chat_{self.streamer_id}"
        
        await self.channel_layer.group_add(self.stream_group, self.channel_name)
        await self.channel_layer.group_add(self.chat_group, self.channel_name)
        
        await self.accept()
        
        await self.send_initial_state()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.stream_group, self.channel_name)
        await self.channel_layer.group_discard(self.chat_group, self.channel_name)
    
    async def send_initial_state(self):
        wishlist = await self.get_active_wishlist()
        donations = await self.get_recent_donations()
        messages = await self.get_recent_messages()
        
        await self.send_json({
            'type': 'initial_state',
            'wishlist': wishlist,
            'donations': donations,
            'messages': messages,
            'is_live': await self.is_stream_live()
        })
    
    @database_sync_to_async
    def get_active_wishlist(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            wishlist_items = WishlistItem.objects.filter(
                streamer=streamer, 
                is_active=True
            ).order_by('-created_at')[:3]
            
            return [{
                'id': item.id,
                'title': item.title,
                'description': item.description,
                'target_amount': float(item.target_amount),
                'current_amount': float(item.current_amount),
                'progress': item.progress_percentage()
            } for item in wishlist_items]
        except StreamerProfile.DoesNotExist:
            return []
    
    @database_sync_to_async
    def get_recent_donations(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            donations = Donation.objects.filter(
                wishlist_item__streamer=streamer
            ).order_by('-timestamp')[:10]
            
            return [{
                'id': donation.id,
                'donor_name': donation.donor_name,
                'amount': float(donation.amount),
                'message': donation.message,
                'timestamp': donation.timestamp.isoformat()
            } for donation in donations]
        except StreamerProfile.DoesNotExist:
            return []
    
    @database_sync_to_async
    def get_recent_messages(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            messages = ChatMessage.objects.filter(
                streamer=streamer
            ).order_by('-timestamp')[:20]
            
            return [{
                'id': msg.id,
                'sender_name': msg.sender_name,
                'message': msg.message,
                'timestamp': msg.timestamp.isoformat(),
                'is_system': msg.is_system
            } for msg in messages]
        except StreamerProfile.DoesNotExist:
            return []
    
    @database_sync_to_async
    def is_stream_live(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            return streamer.is_live
        except StreamerProfile.DoesNotExist:
            return False
    
    async def receive_json(self, content):
        message_type = content.get('type')
        
        if message_type == 'chat_message':
            await self.handle_chat_message(content)
        elif message_type == 'donation':
            await self.handle_donation(content)
        elif message_type == 'stream_control':
            await self.handle_stream_control(content)
    
    async def handle_chat_message(self, content):
        message = content.get('message', '').strip()
        sender_name = content.get('sender_name', 'Аноним')
        
        if message and len(message) <= 500:
            await self.save_chat_message(sender_name, message)
            
            await self.channel_layer.group_send(
                self.chat_group,
                {
                    'type': 'chat_message',
                    'sender_name': sender_name,
                    'message': message,
                    'timestamp': timezone.now().isoformat()
                }
            )
    
    async def handle_donation(self, content):
        donor_name = content.get('donor_name', 'Аноним')
        amount = float(content.get('amount', 0))
        message = content.get('message', '')
        wishlist_id = content.get('wishlist_id')
        
        if amount > 0 and wishlist_id:
            donation_data = await self.process_donation(
                donor_name, amount, message, wishlist_id
            )
            
            if donation_data:
                await self.channel_layer.group_send(
                    self.stream_group,
                    {
                        'type': 'new_donation',
                        'donation': donation_data
                    }
                )
                
                await self.channel_layer.group_send(
                    self.chat_group,
                    {
                        'type': 'chat_message',
                        'sender_name': 'Система',
                        'message': f"🎉 {donor_name} задонатил ${amount}! {message}",
                        'is_system': True
                    }
                )
    
    async def handle_stream_control(self, content):
        action = content.get('action')
        
        if action == 'start_stream':
            await self.start_stream()
        elif action == 'stop_stream':
            await self.stop_stream()
    
    @database_sync_to_async
    def save_chat_message(self, sender_name, message):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            ChatMessage.objects.create(
                streamer=streamer,
                sender_name=sender_name,
                message=message
            )
        except StreamerProfile.DoesNotExist:
            pass
    
    @database_sync_to_async
    def process_donation(self, donor_name, amount, message, wishlist_id):
        try:
            wishlist_item = WishlistItem.objects.get(id=wishlist_id, streamer_id=self.streamer_id)
            
            donation = Donation.objects.create(
                wishlist_item=wishlist_item,
                donor_name=donor_name,
                amount=amount,
                message=message
            )
            
            wishlist_item.current_amount += amount
            wishlist_item.save()
            
            return {
                'id': donation.id,
                'donor_name': donation.donor_name,
                'amount': float(donation.amount),
                'message': donation.message,
                'wishlist_title': wishlist_item.title,
                'progress': wishlist_item.progress_percentage()
            }
        except WishlistItem.DoesNotExist:
            return None
    
    @database_sync_to_async
    def start_stream(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            streamer.is_live = True
            streamer.last_stream_started = timezone.now()
            streamer.save()
            return True
        except StreamerProfile.DoesNotExist:
            return False
    
    @database_sync_to_async
    def stop_stream(self):
        try:
            streamer = StreamerProfile.objects.get(id=self.streamer_id)
            streamer.is_live = False
            streamer.save()
            return True
        except StreamerProfile.DoesNotExist:
            return False
    
    async def chat_message(self, event):
        await self.send_json({
            'type': 'chat_message',
            'sender_name': event['sender_name'],
            'message': event['message'],
            'timestamp': event['timestamp'],
            'is_system': event.get('is_system', False)
        })
    
    async def new_donation(self, event):
        await self.send_json({
            'type': 'new_donation',
            'donation': event['donation']
        })
    
    async def stream_update(self, event):
        await self.send_json({
            'type': 'stream_update',
            'is_live': event['is_live']
        })
    """)
    
    # 10. stream_app/views.py
    write_file(project_root / "stream_app/views.py", """
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.http import StreamingHttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from .models import StreamerProfile, WishlistItem, Donation, ChatMessage
import cv2
import numpy as np
import time
import json
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

@login_required
def streamer_dashboard(request):
    try:
        profile = request.user.streamer_profile
    except StreamerProfile.DoesNotExist:
        return redirect('create_streamer_profile')
    
    wishlist_items = WishlistItem.objects.filter(streamer=profile).order_by('-created_at')[:10]
    recent_donations = Donation.objects.filter(wishlist_item__streamer=profile).order_by('-timestamp')[:10]
    
    context = {
        'profile': profile,
        'wishlist_items': wishlist_items,
        'recent_donations': recent_donations,
        'is_live': profile.is_live
    }
    return render(request, 'streamer/dashboard.html', context)

@login_required
def stream_view(request):
    try:
        profile = request.user.streamer_profile
    except StreamerProfile.DoesNotExist:
        return redirect('create_streamer_profile')
    
    wishlist_items = WishlistItem.objects.filter(streamer=profile, is_active=True).order_by('-created_at')[:2]
    recent_donations = Donation.objects.filter(wishlist_item__streamer=profile).order_by('-timestamp')[:5]
    
    context = {
        'profile': profile,
        'wishlist_items': wishlist_items,
        'recent_donations': recent_donations,
        'stream_ws_url': f"ws://{request.get_host()}/ws/stream/{profile.id}/"
    }
    return render(request, 'streamer/stream.html', context)

@login_required
def settings_view(request):
    try:
        profile = request.user.streamer_profile
    except StreamerProfile.DoesNotExist:
        return redirect('create_streamer_profile')
    
    if request.method == 'POST':
        profile.display_name = request.POST.get('display_name', profile.display_name)
        profile.description = request.POST.get('description', profile.description)
        
        if 'profile_image' in request.FILES:
            profile.profile_image = request.FILES['profile_image']
        
        profile.save()
        return redirect('streamer_dashboard')
    
    context = {
        'profile': profile
    }
    return render(request, 'streamer/settings.html', context)

@login_required
def create_streamer_profile(request):
    if hasattr(request.user, 'streamer_profile'):
        return redirect('streamer_dashboard')
    
    if request.method == 'POST':
        display_name = request.POST.get('display_name', request.user.username)
        StreamerProfile.objects.create(
            user=request.user,
            display_name=display_name
        )
        return redirect('streamer_dashboard')
    
    return render(request, 'streamer/create_profile.html')

class VideoStreamView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        streamer_id = kwargs.get('streamer_id')
        profile = get_object_or_404(StreamerProfile, id=streamer_id, user=request.user)
        
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return JsonResponse({'error': 'Не удалось открыть веб-камеру'}, status=500)
            
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            
            def generate_frames():
                try:
                    while True:
                        success, frame = cap.read()
                        if not success:
                            break
                        
                        # Простое наложение текста для демонстрации
                        cv2.putText(frame, f"Стример: {profile.display_name}", (20, 40), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        
                        if profile.is_live:
                            cv2.putText(frame, "🔴 LIVE", (20, 80), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        
                        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                        frame_bytes = buffer.tobytes()
                        
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                        
                        time.sleep(0.03)
                finally:
                    cap.release()
                    cv2.destroyAllWindows()
            
            return StreamingHttpResponse(generate_frames(),
                                       content_type='multipart/x-mixed-replace; boundary=frame')
                                       
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    """)

    # 11. stream_app/routing.py
    write_file(project_root / "stream_app/routing.py", """
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/stream/(?P<streamer_id>\\w+)/$', consumers.StreamConsumer.as_asgi()),
]
    """)

    # 12. stream_app/urls.py
    write_file(project_root / "stream_app/urls.py", """
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.streamer_dashboard, name='streamer_dashboard'),
    path('stream/', views.stream_view, name='stream_view'),
    path('settings/', views.settings_view, name='settings_view'),
    path('create-profile/', views.create_streamer_profile, name='create_streamer_profile'),
    path('video-feed/<int:streamer_id>/', views.VideoStreamView.as_view(), name='video_feed'),
    
    # Auth URLs
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
]
    """)

    # 13. HTML templates
    templates = {
        'base.html': """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Stream App{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="{% static 'css/stream.css' %}">
    {% block extra_css %}{% endblock %}
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="{% url 'streamer_dashboard' %}">
                <i class="fas fa-video"></i> Stream App
            </a>
            <div class="collapse navbar-collapse">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link {% if request.path == '/' %}active{% endif %}" href="{% url 'streamer_dashboard' %}">
                            <i class="fas fa-home"></i> Дашборд
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link {% if 'stream' in request.path %}active{% endif %}" href="{% url 'stream_view' %}">
                            <i class="fas fa-play-circle"></i> Стрим
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link {% if 'settings' in request.path %}active{% endif %}" href="{% url 'settings_view' %}">
                            <i class="fas fa-cog"></i> Настройки
                        </a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    {% if user.is_authenticated %}
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" id="userDropdown" role="button" data-bs-toggle="dropdown">
                            <i class="fas fa-user"></i> {{ user.username }}
                        </a>
                        <ul class="dropdown-menu dropdown-menu-end">
                            <li><a class="dropdown-item" href="{% url 'settings_view' %}"><i class="fas fa-cog"></i> Профиль</a></li>
                            <li><hr class="dropdown-divider"></li>
                            <li><a class="dropdown-item" href="{% url 'logout' %}"><i class="fas fa-sign-out-alt"></i> Выйти</a></li>
                        </ul>
                    </li>
                    {% else %}
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'login' %}"><i class="fas fa-sign-in-alt"></i> Вход</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'register' %}"><i class="fas fa-user-plus"></i> Регистрация</a>
                    </li>
                    {% endif %}
                </ul>
            </div>
        </div>
    </nav>

    <main class="container my-4">
        <div class="row">
            <div class="col-md-12">
                {% if messages %}
                {% for message in messages %}
                <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
                    {{ message }}
                    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
                </div>
                {% endfor %}
                {% endif %}
                
                {% block content %}{% endblock %}
            </div>
        </div>
    </main>

    <footer class="bg-dark text-white mt-5 p-3 text-center">
        <div class="container">
            <p class="mb-0">&copy; {% now 'Y' %} Stream App. Все права защищены.</p>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
        """,

        'streamer/stream.html': """
{% extends "base.html" %}
{% load static %}

{% block title %}Мой стрим - {{ profile.display_name }}{% endblock %}

{% block extra_css %}
<style>
.video-container {
    position: relative;
    width: 100%;
    height: 0;
    padding-bottom: 56.25%; /* 16:9 Aspect Ratio */
    background: #000;
}

#webcam-video, #overlay-canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.stream-controls {
    position: absolute;
    bottom: 20px;
    left: 20px;
    z-index: 10;
    display: flex;
    gap: 10px;
}

.stream-status {
    position: absolute;
    top: 20px;
    left: 20px;
    z-index: 10;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 5px 15px;
    border-radius: 20px;
    font-weight: bold;
    display: flex;
    gap: 15px;
}

.chat-container {
    height: 400px;
    overflow-y: auto;
    border: 1px solid #ddd;
    border-radius: 5px;
    padding: 10px;
}

.chat-message {
    margin-bottom: 10px;
    padding: 8px;
    border-radius: 5px;
    background: #f8f9fa;
}

.system-message {
    background: #e3f2fd;
    border-left: 3px solid #2196f3;
}

.donation-message {
    background: #fff8e1;
    border-left: 3px solid #ffc107;
}

.wishlist-item {
    border: 1px solid #ddd;
    border-radius: 5px;
    margin-bottom: 10px;
    padding: 10px;
}

.progress {
    height: 10px;
    margin: 5px 0;
}
</style>
{% endblock %}

{% block content %}
<div class="container-fluid p-0">
    <div class="row g-0">
        <!-- Основное видео -->
        <div class="col-md-8">
            <div class="video-container">
                <video id="webcam-video" autoplay muted playsinline></video>
                <canvas id="overlay-canvas"></canvas>
                
                <div class="stream-controls">
                    <button id="start-stream-btn" class="btn btn-danger">
                        <i class="fas fa-video"></i> Начать стрим
                    </button>
                    <button id="stop-stream-btn" class="btn btn-secondary" disabled>
                        <i class="fas fa-stop"></i> Остановить
                    </button>
                </div>
                
                <div class="stream-status">
                    <span id="stream-status-text">⚪ OFFLINE</span>
                    <span id="viewer-count">👥 0</span>
                </div>
            </div>
        </div>
        
        <!-- Панель управления -->
        <div class="col-md-4">
            <div class="card mb-3">
                <div class="card-header bg-dark text-white">
                    <h5 class="mb-0"><i class="fas fa-gift"></i> Активные желания</h5>
                </div>
                <div class="card-body">
                    <div id="wishlist-container">
                        {% for item in wishlist_items %}
                        <div class="wishlist-item mb-3 p-2 border rounded">
                            <h6 class="text-success">{{ item.title }}</h6>
                            <p class="text-muted small">{{ item.description|truncatechars:50 }}</p>
                            <div class="progress mb-2">
                                <div class="progress-bar bg-success" 
                                     role="progressbar" 
                                     style="width: {{ item.progress }}%">
                                    {{ item.progress|floatformat:1 }}%
                                </div>
                            </div>
                            <small class="text-muted">
                                ${{ item.current_amount|floatformat:2 }} / ${{ item.target_amount|floatformat:2 }}
                            </small>
                        </div>
                        {% empty %}
                        <p class="text-muted">Нет активных желаний</p>
                        {% endfor %}
                    </div>
                    <button class="btn btn-primary w-100 mt-2" data-bs-toggle="modal" data-bs-target="#addWishlistModal">
                        <i class="fas fa-plus"></i> Добавить желание
                    </button>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header bg-dark text-white">
                    <h5 class="mb-0"><i class="fas fa-comments"></i> Чат</h5>
                </div>
                <div class="card-body chat-container">
                    <div id="chat-messages" class="mb-3">
                        {% for message in recent_donations %}
                        <div class="chat-message system-message">
                            <small class="text-muted">{{ message.timestamp|date:"H:i" }}</small>
                            <p class="mb-0"><strong>🎉 {{ message.donor_name }}</strong> задонатил ${{ message.amount }}!</p>
                            <p class="mb-0 text-muted">"{{ message.message|truncatechars:30 }}"</p>
                        </div>
                        {% endfor %}
                    </div>
                    
                    <div class="input-group">
                        <input type="text" id="chat-input" class="form-control" placeholder="Введите сообщение...">
                        <button id="send-chat-btn" class="btn btn-primary">
                            <i class="fas fa-paper-plane"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Модальное окно для добавления желания -->
<div class="modal fade" id="addWishlistModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">Добавить желание</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
            </div>
            <div class="modal-body">
                <form id="wishlist-form">
                    <div class="mb-3">
                        <label class="form-label">Название</label>
                        <input type="text" class="form-control" name="title" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Описание</label>
                        <textarea class="form-control" name="description" rows="3" required></textarea>
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Целевая сумма ($)</label>
                        <input type="number" class="form-control" name="target_amount" step="0.01" min="1" required>
                    </div>
                </form>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
                <button type="button" class="btn btn-success" id="save-wishlist-btn">Сохранить</button>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block extra_js %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    const videoElement = document.getElementById('webcam-video');
    const canvasElement = document.getElementById('overlay-canvas');
    const ctx = canvasElement.getContext('2d');
    
    // Настройка canvas
    function setupCanvas() {
        const container = document.querySelector('.video-container');
        canvasElement.width = container.offsetWidth;
        canvasElement.height = container.offsetHeight;
    }
    
    // Запрос веб-камеры
    async function startWebcam() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { width: 1280, height: 720 },
                audio: false
            });
            
            videoElement.srcObject = stream;
            
            videoElement.onloadedmetadata = function() {
                setupCanvas();
                requestAnimationFrame(renderFrame);
            };
            
        } catch (err) {
            console.error('Ошибка веб-камеры:', err);
            alert('Не удалось получить доступ к веб-камере: ' + err.message);
        }
    }
    
    // Рендеринг кадров
    function renderFrame() {
        if (videoElement.readyState === videoElement.HAVE_ENOUGH_DATA) {
            ctx.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);
            drawOverlay();
        }
        requestAnimationFrame(renderFrame);
    }
    
    // Наложение данных
    function drawOverlay() {
        const isLive = document.getElementById('stream-status-text').textContent.includes('LIVE');
        
        // Статус
        ctx.fillStyle = isLive ? 'rgba(255, 0, 0, 0.8)' : 'rgba(100, 100, 100, 0.8)';
        ctx.fillRect(10, 10, 120, 30);
        ctx.fillStyle = 'white';
        ctx.font = 'bold 16px Arial';
        ctx.fillText(isLive ? '🔴 LIVE' : '⚪ OFFLINE', 20, 30);
        
        // Название стримера
        ctx.fillStyle = 'rgba(0, 255, 0, 0.9)';
        ctx.font = 'bold 14px Arial';
        ctx.fillText('Стример: {{ profile.display_name }}', 20, 60);
    }
    
    // Обработчики кнопок
    document.getElementById('start-stream-btn').addEventListener('click', function() {
        document.getElementById('stream-status-text').textContent = '🔴 LIVE';
        this.disabled = true;
        document.getElementById('stop-stream-btn').disabled = false;
    });
    
    document.getElementById('stop-stream-btn').addEventListener('click', function() {
        document.getElementById('stream-status-text').textContent = '⚪ OFFLINE';
        this.disabled = true;
        document.getElementById('start-stream-btn').disabled = false;
    });
    
    // Отправка сообщения в чат
    document.getElementById('send-chat-btn').addEventListener('click', function() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        
        if (message) {
            addChatMessage({
                sender_name: '{{ user.username }}',
                message: message,
                timestamp: new Date().toISOString(),
                is_system: false
            });
            input.value = '';
        }
    });
    
    // Добавление сообщения в чат
    function addChatMessage(data) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = data.is_system ? 'chat-message system-message' : 'chat-message';
        
        const time = new Date(data.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        
        messageDiv.innerHTML = `
            <small class="text-muted">${time}</small>
            <p class="mb-0"><strong>${data.is_system ? '🎉 Система' : data.sender_name}</strong>: ${data.message}</p>
        `;
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // Инициализация
    window.addEventListener('resize', setupCanvas);
    setupCanvas();
    startWebcam();
});
</script>
{% endblock %}
        """
    }

    for filename, content in templates.items():
        template_path = project_root / "stream_app" / "templates" / "streamer" / filename
        template_path.parent.mkdir(parents=True, exist_ok=True)
        write_file(template_path, content)

    # 14. CSS файл
    write_file(project_root / "stream_app/static/css/stream.css", """
body {
    padding-top: 0;
    background-color: #f8f9fa;
}

.main-video-section {
    position: relative;
    height: 100vh;
    min-height: 600px;
}

.video-container {
    position: relative;
    width: 100%;
    height: 100%;
    background: #000;
}

#webcam-video, #overlay-canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.stream-controls {
    position: absolute;
    bottom: 20px;
    left: 20px;
    z-index: 10;
    display: flex;
    gap: 10px;
}

.stream-status {
    position: absolute;
    top: 20px;
    left: 20px;
    z-index: 10;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 5px 15px;
    border-radius: 20px;
    font-weight: bold;
    display: flex;
    gap: 15px;
}

.control-panel {
    height: 100vh;
    overflow-y: auto;
    padding: 20px;
}

.chat-container {
    height: 400px;
    overflow-y: auto;
    border: 1px solid #ddd;
    border-radius: 5px;
    padding: 10px;
    background: white;
}

.chat-message {
    margin-bottom: 10px;
    padding: 8px;
    border-radius: 5px;
    background: #f8f9fa;
    border-left: 3px solid #007bff;
}

.system-message {
    background: #e3f2fd;
    border-left: 3px solid #2196f3;
}

.donation-message {
    background: #fff8e1;
    border-left: 3px solid #ffc107;
}

.wishlist-item {
    border: 1px solid #ddd;
    border-radius: 5px;
    margin-bottom: 10px;
    padding: 10px;
    background: white;
}

.progress {
    height: 10px;
    margin: 5px 0;
}

.progress-bar {
    height: 100%;
}
    """)

    # 15. README.md
    write_file(project_root / "README.md", """
# Stream App

Приложение для стриминга с наложением данных и системой донатов.

## 🚀 Особенности

- Захват видео с веб-камеры в браузере
- Наложение данных в реальном времени (желания, донаты, статус)
- Чат в реальном времени через WebSockets
- Система донатов с прогрессом выполнения желаний
- Адаптивный дизайн для мобильных устройств
- Интеграция с Telegram ботом

## 🛠️ Технологии

- **Backend**: Django + Django Channels
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Video Processing**: OpenCV.js (в браузере)
- **Real-time**: WebSockets через Django Channels
- **Database**: SQLite (для разработки)

## 📋 Установка

### 1. Клонирование репозитория
```bash
git clone https://github.com/yourusername/stream-app.git
cd stream-app
