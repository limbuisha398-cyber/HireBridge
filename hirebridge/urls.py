
from django.urls import path
from . import views

urlpatterns = [
    # Home and Authentication
    path('', views.user_login, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboard and Profile
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),

    # Resume
    path('create-resume/', views.create_resume, name='create_resume'),
    path('resume/<int:resume_id>/', views.resume_detail, name='resume_detail'),

    # Education
    path('resume/<int:resume_id>/education/',
         views.add_education, name='add_education'),
    path('education/<int:education_id>/edit/',
         views.edit_education, name='edit_education'),

    # Skills
    path('skill/<int:skill_id>/edit/',
         views.edit_skill, name='edit_skill'),

    # Projects
    path('project/<int:project_id>/edit/',
         views.edit_project, name='edit_project'),

    # Certifications
    path('certification/<int:certification_id>/edit/',
         views.edit_certification, name='edit_certification'),
]
