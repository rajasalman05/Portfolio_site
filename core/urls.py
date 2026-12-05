from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('projects/<slug:slug>/', views.project_detail, name='project_detail'),
    path('resume-builder/', views.resume_builder, name='resume_builder'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('api/ai-status/', views.ai_status, name='ai_status'),
    path('api/resume-ai/', views.resume_ai_api, name='resume_ai_api'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
]
