from django.urls import path

from . import dashboard_views as v

app_name = 'dashboard'

urlpatterns = [
    path('login/', v.DashboardLogin.as_view(), name='login'),
    path('logout/', v.DashboardLogout.as_view(), name='logout'),
    path('', v.overview, name='overview'),
    path('projects/', v.project_list, name='projects'),
    path('projects/new/', v.project_edit, name='project_new'),
    path('projects/<int:pk>/', v.project_edit, name='project_edit'),
    path('projects/<int:pk>/delete/', v.project_delete, name='project_delete'),
    path('messages/', v.message_list, name='messages'),
    path('messages/<int:pk>/', v.message_detail, name='message'),
    path('messages/<int:pk>/action/', v.message_action, name='message_action'),
    path('about/', v.profile_edit, name='profile'),
    path('visitors/', v.visitors, name='visitors'),
]

for _kind in ('skills', 'certifications'):
    urlpatterns += [
        path(f'{_kind}/', v.simple_list, {'kind': _kind}, name=f'{_kind}'),
        path(f'{_kind}/<int:pk>/', v.simple_edit, {'kind': _kind}, name=f'{_kind}_edit'),
        path(f'{_kind}/<int:pk>/delete/', v.simple_delete, {'kind': _kind}, name=f'{_kind}_delete'),
    ]
