from django import forms
from django.utils.text import slugify

from .models import Certification, Profile, Project, Skill

MAX_IMAGE_MB = 5


def _check_size(f, label):
    if f and hasattr(f, 'size') and f.size > MAX_IMAGE_MB * 1024 * 1024:
        raise forms.ValidationError(f"{label} must be smaller than {MAX_IMAGE_MB} MB.")
    return f


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'slug', 'short_description', 'description', 'tech_stack',
                  'image', 'live_url', 'github_url', 'featured', 'order']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 6}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/png,image/jpeg,image/webp'}),
        }
        help_texts = {
            'slug': "Web address name, e.g. waterlink. Leave empty to make it from the title.",
            'live_url': "Leave empty if the site is offline — the project still shows, without a Live button.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False

    def clean_image(self):
        return _check_size(self.cleaned_data.get('image'), "Image")

    def clean_slug(self):
        slug = slugify(self.cleaned_data.get('slug') or self.cleaned_data.get('title') or '')
        if not slug:
            raise forms.ValidationError("Please enter a title.")
        clash = Project.objects.filter(slug=slug).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("Another project already uses this name. Choose a different one.")
        return slug


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['full_name', 'role_title', 'tagline', 'bio', 'email', 'location', 'avatar', 'resume',
                  'github_url', 'linkedin_url', 'twitter_url', 'years_experience']
        widgets = {'bio': forms.Textarea(attrs={'rows': 6})}

    def clean_avatar(self):
        return _check_size(self.cleaned_data.get('avatar'), "Photo")

    def clean_resume(self):
        f = self.cleaned_data.get('resume')
        if f and hasattr(f, 'name') and hasattr(f, 'size'):
            if not f.name.lower().endswith('.pdf'):
                raise forms.ValidationError("CV must be a PDF file.")
            _check_size(f, "CV")
        return f


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'category', 'proficiency', 'order']
        widgets = {'proficiency': forms.NumberInput(attrs={'min': 0, 'max': 100})}

    def clean_proficiency(self):
        v = self.cleaned_data['proficiency']
        if v > 100:
            raise forms.ValidationError("Use a number from 0 to 100.")
        return v


class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ['kind', 'title', 'issuer', 'detail', 'period', 'highlight', 'status', 'order']
