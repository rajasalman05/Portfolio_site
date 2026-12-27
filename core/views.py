import json
import logging
import re
import time

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from .security import hit_limit, ip_limited
from django.views.decorators.http import require_GET, require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.html import strip_tags
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Profile, Skill, Project, Experience, Education, Certification, Post, ContactMessage
from . import ai

logger = logging.getLogger(__name__)

CONTACT_COOLDOWN_SECONDS = 30


def reading_time(text):
    """Rough reading time in minutes (≈200 words/min), minimum 1."""
    words = len(re.findall(r'\w+', strip_tags(text or '')))
    return max(1, round(words / 200))


OWNER_EMAIL = 'rajasalman044164@gmail.com'


def _notify_owner(subject, body, reply_to=None):
    """
    Email the site owner. Returns True if a provider accepted the message.

    1. Resend over HTTPS (RESEND_API_KEY) - works on Render's free plan, which
       blocks SMTP ports 25/465/587.
    2. Gmail SMTP (EMAIL_HOST_USER / EMAIL_HOST_PASSWORD) - fine locally or on paid hosting.
    """
    import os
    import requests

    resend_key = os.environ.get('RESEND_API_KEY', '').strip()
    if resend_key:
        try:
            payload = {
                'from': os.environ.get('RESEND_FROM', '').strip() or 'RSN Portfolio <onboarding@resend.dev>',
                'to': [os.environ.get('CONTACT_TO_EMAIL', '').strip() or OWNER_EMAIL],
                'subject': subject,
                'text': body,
            }
            if reply_to:
                payload['reply_to'] = [reply_to]
            resp = requests.post(
                'https://api.resend.com/emails',
                headers={'Authorization': f'Bearer {resend_key}', 'Content-Type': 'application/json'},
                json=payload,
                timeout=15,
            )
            if resp.status_code in (200, 201):
                return True
            logger.error("Resend rejected the email: %s %s", resp.status_code, resp.text[:300])
        except Exception:
            logger.exception("Resend request failed")

    if settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD:
        try:
            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL or OWNER_EMAIL,
                recipient_list=[OWNER_EMAIL],
                fail_silently=False,
            )
            return True
        except Exception:
            logger.exception("SMTP send failed")
    return False


def index(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()

        # Spam guard 1: hidden honeypot field — real users never fill it.
        if request.POST.get('website', '').strip():
            messages.success(request, "Thanks! Your message has been sent successfully.")
            return redirect('/#contact')

        # Spam guard 2: one message per session every 30 seconds.
        last_sent = request.session.get('contact_last_sent', 0)
        if time.time() - last_sent < CONTACT_COOLDOWN_SECONDS:
            messages.error(request, "You just sent a message — please wait a few seconds before sending another.")
            return redirect('/#contact')

        # Spam guard 3: at most 5 messages per hour from one IP (cookies can't reset this).
        if ip_limited(request, 'contact', limit=5, window_seconds=3600):
            messages.error(request, "Too many messages from your connection. Please try again later or email directly.")
            return redirect('/#contact')

        # Keep fields single-line and within the database limits.
        name = ' '.join(name.split())[:120]
        subject = ' '.join(subject.split())[:200]
        phone = ' '.join(phone.split())[:30]
        message_text = message_text[:5000]
        try:
            validate_email(email)
            if len(email) > 254:
                raise ValidationError('too long')
        except ValidationError:
            messages.error(request, "Please enter a valid email address.")
            return redirect('/#contact')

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
New Contact Form Submission from {request.get_host()}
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

            # 3. Email me — never let a mail problem break the form
            if not _notify_owner(email_subject, email_body, reply_to=email):
                logger.error("Contact form: owner notification NOT delivered (message is saved in the admin)")

            if saved:
                request.session['contact_last_sent'] = time.time()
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
        'certifications': Certification.objects.filter(kind='certification'),
        'achievements': Certification.objects.filter(kind='achievement'),
        'experiences': Experience.objects.all(),
        'posts': Post.objects.filter(is_published=True)[:3],
    }
    return render(request, 'index.html', context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    projects = list(Project.objects.all())
    idx = next((i for i, p in enumerate(projects) if p.pk == project.pk), 0)
    context = {
        'project': project,
        'prev_project': projects[idx - 1] if idx > 0 else None,
        'next_project': projects[idx + 1] if idx < len(projects) - 1 else None,
        'profile': Profile.objects.first(),
    }
    return render(request, 'project_detail.html', context)


def blog_list(request):
    posts = list(Post.objects.filter(is_published=True))
    for post in posts:
        post.reading_time = reading_time(post.content)
    return render(request, 'blog_list.html', {'posts': posts, 'profile': Profile.objects.first()})


def blog_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    post.reading_time = reading_time(post.content)
    more_posts = Post.objects.filter(is_published=True).exclude(pk=post.pk)[:2]
    return render(request, 'blog_detail.html', {
        'post': post,
        'more_posts': more_posts,
        'share_url': request.build_absolute_uri(),
        'profile': Profile.objects.first(),
    })


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /dashboard/",
        "",
        f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


# ==========================================================================
# AI chatbot + resume builder
# ==========================================================================

def _rate_limited(request, key, limit, window_seconds):
    """Simple per-session sliding-window limiter. Returns True if over the limit."""
    now = time.time()
    stamps = [t for t in request.session.get(key, []) if now - t < window_seconds]
    if len(stamps) >= limit:
        request.session[key] = stamps
        return True
    stamps.append(now)
    request.session[key] = stamps
    return False


def _json_body(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return None


@csrf_exempt  # read-only AI answer; rate-limited per session
@require_POST
def chat_api(request):
    data = _json_body(request)
    if not isinstance(data, dict):
        return JsonResponse({'error': 'Invalid request.'}, status=400)

    raw = data.get('messages') or []
    history = []
    for m in raw[-12:]:
        if not isinstance(m, dict):
            continue
        role = 'model' if m.get('role') in ('bot', 'model', 'assistant') else 'user'
        text = str(m.get('text', ''))[:1000].strip()
        if text:
            history.append({'role': role, 'text': text})
    # Gemini expects the conversation to start with the user and end with the user
    while history and history[0]['role'] != 'user':
        history.pop(0)
    if not history or history[-1]['role'] != 'user':
        return JsonResponse({'error': 'Please type a message.'}, status=400)

    if (_rate_limited(request, 'chat_stamps', limit=25, window_seconds=600)
            or ip_limited(request, 'chat', limit=40, window_seconds=600)
            or hit_limit('chat:all', limit=1500, window_seconds=86400)):
        return JsonResponse({
            'reply': "You're sending messages very fast 🙂 Please wait a few minutes — or reach Salman directly on [WhatsApp](https://wa.me/923710282405).",
            'source': 'limit',
        })

    question = history[-1]['text']
    try:
        reply = ai.generate(ai.chatbot_system_prompt(), history, max_tokens=500, temperature=0.6)
        source = 'ai'
    except ai.AIUnavailable as exc:
        logger.info("Chatbot using offline answers: %s", exc)
        reply = ai.offline_answer(question)
        source = 'offline'
    except Exception:
        logger.exception("Chatbot crashed")
        reply = ai.offline_answer(question)
        source = 'offline'
    return JsonResponse({'reply': reply, 'source': source})


RESUME_TASKS = {
    'summary': (
        "Rewrite this as a strong professional resume summary (2–4 sentences, first person implied, no 'I'). "
        "Keep every fact; don't invent numbers, employers or skills. Return only the summary text."
    ),
    'bullets': (
        "Rewrite these job/project notes as 3–5 concise resume bullet points. Start each with a strong action verb, "
        "keep all facts, don't invent metrics. Return ONLY the bullets, one per line, each starting with '- '."
    ),
    'skills': (
        "Clean up this skills list for a resume: fix spelling and capitalisation, remove duplicates, group similar items. "
        "Return ONLY a comma-separated list."
    ),
}


@csrf_exempt  # read-only AI rewrite; rate-limited per session
@require_POST
def resume_ai_api(request):
    data = _json_body(request)
    if not isinstance(data, dict):
        return JsonResponse({'error': 'Invalid request.'}, status=400)
    task = data.get('task')
    text = str(data.get('text', ''))[:3000].strip()
    role = str(data.get('role', ''))[:150].strip()
    if task not in RESUME_TASKS:
        return JsonResponse({'error': 'Unknown task.'}, status=400)
    if len(text) < 3:
        return JsonResponse({'error': 'Write something first, then let AI improve it.'}, status=400)
    if not ai.is_configured():
        return JsonResponse({'error': 'AI is not set up on this site yet.'}, status=503)
    if (_rate_limited(request, 'resume_ai_stamps', limit=15, window_seconds=600)
            or ip_limited(request, 'resume_ai', limit=20, window_seconds=600)
            or hit_limit('resume_ai:all', limit=500, window_seconds=86400)):
        return JsonResponse({'error': 'Too many AI requests — please wait a few minutes.'}, status=429)

    system = ("You are an expert resume writer. Write in clear, professional English. "
              "Output plain text only — no markdown headings, no quotes, no commentary.")
    prompt = RESUME_TASKS[task] + (f"\n\nTarget role: {role}" if role else "") + f"\n\nText:\n{text}"
    try:
        result = ai.generate(system, [{'role': 'user', 'text': prompt}], max_tokens=500, temperature=0.4)
    except ai.AIUnavailable:
        return JsonResponse({'error': 'AI is busy right now (free limit reached?). Please try again later.'}, status=503)
    return JsonResponse({'result': result.strip().strip('"')})


def resume_builder(request):
    """Free resume builder. 'Load sample' fills it with the site owner's real data."""
    profile = Profile.objects.first()
    sample = {
        'name': getattr(profile, 'full_name', '') or 'Raja Salman Nadeem',
        'title': getattr(profile, 'role_title', '') or 'Full-Stack Developer & UI/UX Designer',
        'email': getattr(profile, 'email', '') or 'rajasalman044164@gmail.com',
        'phone': '+92 371 0282405',
        'location': getattr(profile, 'location', '') or 'Karachi, Pakistan',
        'website': request.build_absolute_uri('/'),
        'linkedin': getattr(profile, 'linkedin_url', '') or '',
        'summary': getattr(profile, 'bio', '') or '',
        'experience': [
            {
                'role': e.role, 'company': e.company,
                'start': e.start_date.strftime('%b %Y'),
                'end': 'Present' if e.is_current() else e.end_date.strftime('%b %Y'),
                'details': e.description,
            } for e in Experience.objects.all()
        ],
        'education': [
            {
                'degree': e.degree, 'school': e.institution,
                'start': e.start_date.strftime('%Y'),
                'end': 'Present' if e.is_current() else e.end_date.strftime('%Y'),
                'details': e.description,
            } for e in Education.objects.all()
        ],
        'skills': ', '.join(s.name for s in Skill.objects.all()),
        'projects': [
            {'name': p.title, 'link': p.live_url or p.github_url, 'details': p.short_description}
            for p in Project.objects.all()[:4]
        ],
        'languages': 'English, Urdu',
    }
    return render(request, 'resume_builder.html', {
        'profile': profile,
        'sample_resume': sample,
        'ai_enabled': ai.is_configured(),
    })


@require_GET
@staff_member_required(login_url='dashboard:login')
def ai_status(request):
    """Quick health check (owner only): log in to /dashboard/, then open /api/ai-status/."""
    import os
    data = {
        'chatbot': 'ok',
        'gemini_key_set': ai.gemini_configured(),
        'groq_key_set': ai.groq_configured(),
        'model': os.environ.get('GEMINI_MODEL', '').strip() or ai.DEFAULT_MODEL,
    }
    # /api/ai-status/?test=1 makes one tiny real Gemini call and reports why it
    # failed (an HTTP status or short reason, never the key).
    if request.GET.get('test') == '1' and ai.is_configured():
        if _rate_limited(request, 'ai_test_stamps', limit=5, window_seconds=600):
            data['test'] = 'rate limited, try again in a few minutes'
        else:
            try:
                ai.generate('Reply with the single word: ok', [{'role': 'user', 'text': 'ping'}], max_tokens=10)
                data['test'] = 'ok'
            except ai.AIUnavailable as exc:
                data['test'] = f'failed: {exc}'
    return JsonResponse(data)
