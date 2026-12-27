"""Owner dashboard at /dashboard/ — projects, messages, about/skills and visitors."""
import os
from datetime import timedelta

from django import forms
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST

from .dashboard_forms import CertificationForm, ProfileForm, ProjectForm, SkillForm
from .security import client_ip
from .models import Certification, ContactMessage, PageView, Profile, Project, Skill

staff_required = staff_member_required(login_url='dashboard:login')

LOGIN_LIMIT = 5          # failed tries ...
LOGIN_WINDOW = 15 * 60   # ... per 15 minutes, per IP and per username


# --------------------------------------------------------------------------- login

class StaffAuthForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("This account can't open the dashboard.", code='not_staff')


class DashboardLogin(auth_views.LoginView):
    template_name = 'dashboard/login.html'
    authentication_form = StaffAuthForm
    redirect_authenticated_user = True

    def _keys(self):
        username = (self.request.POST.get('username') or '').strip().lower()[:150]
        return [f"dash-login-fail:ip:{client_ip(self.request)}", f"dash-login-fail:user:{username}"]

    def _blocked(self):
        return any(cache.get(k, 0) >= LOGIN_LIMIT for k in self._keys())

    def post(self, request, *args, **kwargs):
        if self._blocked():
            form = self.get_form()
            form.errors.clear()
            form.add_error(None, "Too many wrong tries. Please wait 15 minutes and try again.")
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        for key in self._keys():
            cache.set(key, cache.get(key, 0) + 1, LOGIN_WINDOW)
        return super().form_invalid(form)

    def form_valid(self, form):
        for key in self._keys():
            cache.delete(key)
        return super().form_valid(form)

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy('dashboard:overview')


class DashboardLogout(auth_views.LogoutView):
    next_page = reverse_lazy('dashboard:login')


def _security_warnings():
    from django.conf import settings
    warnings = []
    if getattr(settings, 'USING_INSECURE_SECRET_KEY', False):
        warnings.append("SECRET_KEY is missing or too short (needs 40+ characters). Set a long random SECRET_KEY in Render > Environment.")
    if settings.DEBUG:
        warnings.append("DEBUG is on. Set DEBUG to False in Render > Environment.")
    if os.environ.get('DJANGO_ADMIN_PASSWORD'):
        warnings.append("Delete DJANGO_ADMIN_PASSWORD from Render > Environment now that you can log in.")
    return warnings


def _base_ctx(active):
    return {'active': active, 'unread_count': ContactMessage.objects.filter(is_read=False).count(),
            'security_warnings': _security_warnings()}


# --------------------------------------------------------------------------- overview

def _daily_series(days):
    start = timezone.localdate() - timedelta(days=days - 1)
    rows = (PageView.objects.filter(created_at__date__gte=start)
            .annotate(day=TruncDate('created_at')).values('day')
            .annotate(views=Count('id'), visitors=Count('visitor', distinct=True)))
    by_day = {r['day']: r for r in rows}
    series = []
    for i in range(days):
        d = start + timedelta(days=i)
        r = by_day.get(d, {})
        series.append({'day': d, 'views': r.get('views', 0), 'visitors': r.get('visitors', 0)})
    top = max([s['views'] for s in series] + [1])
    for s in series:
        s['pct'] = round(s['views'] * 100 / top)
    return series


@staff_required
def overview(request):
    today = timezone.localdate()
    week = PageView.objects.filter(created_at__date__gt=today - timedelta(days=7))
    ctx = _base_ctx('overview')
    ctx.update({
        'project_count': Project.objects.count(),
        'message_count': ContactMessage.objects.count(),
        'views_today': PageView.objects.filter(created_at__date=today).count(),
        'visitors_week': week.values('visitor').distinct().count(),
        'series': _daily_series(14),
        'top_pages': week.values('path').annotate(n=Count('id')).order_by('-n')[:6],
        'latest_messages': ContactMessage.objects.all()[:5],
        'profile': Profile.objects.first(),
    })
    return render(request, 'dashboard/overview.html', ctx)


# --------------------------------------------------------------------------- projects

@staff_required
def project_list(request):
    ctx = _base_ctx('projects')
    ctx['projects'] = Project.objects.all()
    return render(request, 'dashboard/project_list.html', ctx)


@staff_required
def project_edit(request, pk=None):
    project = get_object_or_404(Project, pk=pk) if pk else None
    form = ProjectForm(request.POST or None, request.FILES or None, instance=project)
    if request.method == 'POST' and form.is_valid():
        saved = form.save()
        messages.success(request, f"“{saved.title}” saved.")
        return redirect('dashboard:projects')
    ctx = _base_ctx('projects')
    ctx.update({'form': form, 'project': project,
                'title': f"Edit · {project.title}" if project else "New project"})
    return render(request, 'dashboard/form.html', ctx)


@staff_required
@require_POST
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    project.delete()
    messages.success(request, f"“{project.title}” deleted.")
    return redirect('dashboard:projects')


# --------------------------------------------------------------------------- messages

@staff_required
def message_list(request):
    qs = ContactMessage.objects.all()
    show = request.GET.get('show', 'all')
    if show == 'unread':
        qs = qs.filter(is_read=False)
    page = Paginator(qs, 20).get_page(request.GET.get('page'))
    ctx = _base_ctx('messages')
    ctx.update({'page': page, 'show': show})
    return render(request, 'dashboard/message_list.html', ctx)


@staff_required
def message_detail(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=['is_read'])
    ctx = _base_ctx('messages')
    ctx['msg'] = msg
    return render(request, 'dashboard/message_detail.html', ctx)


@staff_required
@require_POST
def message_action(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    action = request.POST.get('action')
    if action == 'delete':
        msg.delete()
        messages.success(request, "Message deleted.")
        return redirect('dashboard:messages')
    if action == 'unread':
        msg.is_read = False
        msg.save(update_fields=['is_read'])
        messages.success(request, "Marked as unread.")
    return redirect('dashboard:messages')


# --------------------------------------------------------------------------- about, skills, certifications

@staff_required
def profile_edit(request):
    profile = Profile.objects.first()
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "About section saved.")
        return redirect('dashboard:profile')
    ctx = _base_ctx('profile')
    ctx.update({'form': form, 'title': 'About me'})
    return render(request, 'dashboard/form.html', ctx)


SIMPLE_MODELS = {
    'skills': (Skill, SkillForm, 'Skills', ['name', 'category', 'proficiency', 'order']),
    'certifications': (Certification, CertificationForm, 'Certifications & achievements', ['title', 'kind', 'issuer', 'period', 'order']),
}


@staff_required
def simple_list(request, kind):
    model, form_cls, label, cols = SIMPLE_MODELS[kind]
    form = form_cls(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"Added to {label.lower()}.")
        return redirect(f'dashboard:{kind}')
    rows = []
    for obj in model.objects.all():
        rows.append({'obj': obj, 'cells': [
            getattr(obj, f'get_{c}_display')() if c in ('category', 'kind') else getattr(obj, c) for c in cols]})
    ctx = _base_ctx(kind)
    ctx.update({'kind': kind, 'label': label, 'cols': cols, 'rows': rows, 'form': form})
    return render(request, 'dashboard/simple_list.html', ctx)


@staff_required
def simple_edit(request, kind, pk):
    model, form_cls, label, _ = SIMPLE_MODELS[kind]
    obj = get_object_or_404(model, pk=pk)
    form = form_cls(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Saved.")
        return redirect(f'dashboard:{kind}')
    ctx = _base_ctx(kind)
    ctx.update({'form': form, 'title': f"Edit · {obj}", 'back': kind})
    return render(request, 'dashboard/form.html', ctx)


@staff_required
@require_POST
def simple_delete(request, kind, pk):
    model = SIMPLE_MODELS[kind][0]
    get_object_or_404(model, pk=pk).delete()
    messages.success(request, "Deleted.")
    return redirect(f'dashboard:{kind}')


# --------------------------------------------------------------------------- visitors

@staff_required
def visitors(request):
    days = 30 if request.GET.get('range') == '30' else 7
    since = timezone.localdate() - timedelta(days=days - 1)
    qs = PageView.objects.filter(created_at__date__gte=since)
    total = qs.count()
    devices = {r['device']: r['n'] for r in qs.values('device').annotate(n=Count('id'))}
    mobile_pct = round(devices.get('mobile', 0) * 100 / total) if total else 0
    ctx = _base_ctx('visitors')
    ctx.update({
        'days': days,
        'total_views': total,
        'unique_visitors': qs.values('visitor').distinct().count(),
        'mobile_pct': mobile_pct,
        'series': _daily_series(days),
        'top_pages': qs.values('path').annotate(n=Count('id')).order_by('-n')[:10],
        'top_referrers': qs.exclude(referrer='').values('referrer').annotate(n=Count('id')).order_by('-n')[:10],
        'recent': qs[:15],
    })
    return render(request, 'dashboard/visitors.html', ctx)
