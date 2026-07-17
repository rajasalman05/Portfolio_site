from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Profile, Skill, Project, Experience, Education, Post, ContactMessage


def index(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()

        if name and email and message_text:
            ContactMessage.objects.create(
                name=name, email=email, phone=phone, subject=subject, message=message_text
            )
            messages.success(request, "Thanks! Your message has been sent successfully.")
        else:
            messages.error(request, "Please fill in your name, email and message.")
        return redirect('index')

    profile = Profile.objects.first()
    coding_skills = Skill.objects.exclude(category='professional')
    professional_skills = Skill.objects.filter(category='professional')

    context = {
        'profile': profile,
        'coding_skills': coding_skills,
        'professional_skills': professional_skills,
        'projects': Project.objects.all(),
        'educations': Education.objects.all(),
        'experiences': Experience.objects.all(),
        'posts': Post.objects.filter(is_published=True)[:3],
    }
    return render(request, 'index.html', context)


def blog_list(request):
    posts = Post.objects.filter(is_published=True)
    return render(request, 'blog_list.html', {'posts': posts, 'profile': Profile.objects.first()})


def blog_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    return render(request, 'blog_detail.html', {'post': post, 'profile': Profile.objects.first()})
