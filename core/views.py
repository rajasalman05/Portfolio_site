import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Profile, Skill, Project, Experience, Education, Post, ContactMessage

logger = logging.getLogger(__name__)


def index(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()

        if name and email and message_text:
            # 1. Database Storage (guarded — a DB hiccup should never 500 the page)
            saved = True
            try:
                ContactMessage.objects.create(
                    name=name, email=email, phone=phone, subject=subject, message=message_text
                )
            except Exception:
                saved = False
                logger.exception("Contact form: failed to save ContactMessage to the database")

            # 2. Email Body Format
            email_subject = f"[RSN Portfolio] New Message from {name}"
            if subject:
                email_subject += f" - {subject}"

            email_body = f"""
New Contact Form Submission from rsnportfolio.site
==================================================

Sender Name:  {name}
Sender Email: {email}
Phone Number: {phone if phone else 'N/A'}
Subject:      {subject if subject else 'N/A'}

Message:
--------------------------------------------------
{message_text}
==================================================
"""

            # 3. Crash-Safe Email Sending
            try:
                # NOTE: getattr(settings, 'DEFAULT_FROM_EMAIL', 'fallback') never used the
                # fallback because the attribute always exists (it's just None when
                # EMAIL_HOST_USER isn't set) — `or` actually falls back correctly.
                from_email = settings.DEFAULT_FROM_EMAIL or 'rajasalman044164@gmail.com'
                send_mail(
                    subject=email_subject,
                    message=email_body,
                    from_email=from_email,
                    recipient_list=['rajasalman044164@gmail.com'],
                    fail_silently=True,
                )
            except Exception:
                logger.exception("Contact form: failed to send notification email")

            if saved:
                messages.success(request, "Thanks! Your message has been sent successfully.")
            else:
                messages.error(request, "Sorry, something went wrong saving your message. Please try again in a bit or email us directly.")
        else:
            messages.error(request, "Please fill in your name, email and message.")

        # #contact append kiya gaya hai taake page reload hone ke baad direct contact section par focus ho
        return redirect('/#contact')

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