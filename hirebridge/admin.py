
from django.contrib import admin
from .models import (
    UserProfile,
    UserPhone,
    AdminProfile,
    AdminPhone,
    Resume,
    Education,
    Skill,
    WorkExperience,
    Project,
    Certification,
    CVUpload,
    ScoringCriteria,
    CVScore,
    Suggestion,
    ScoreDetail,
    Application,
)


# CVScore Admin
@admin.register(CVScore)
class CVScoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume', 'score', 'scored_date')
    search_fields = ('resume__title',)
    list_filter = ('scored_date',)


# Other Models
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'address')
    search_fields = ('user__username',)


@admin.register(UserPhone)
class UserPhoneAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_profile')


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user')


@admin.register(AdminPhone)
class AdminPhoneAdmin(admin.ModelAdmin):
    list_display = ('id',)


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user')
    search_fields = ('title',)


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume')


@admin.register(WorkExperience)
class WorkExperienceAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume')


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'resume')


@admin.register(CVUpload)
class CVUploadAdmin(admin.ModelAdmin):
    list_display = ('id',)


@admin.register(ScoringCriteria)
class ScoringCriteriaAdmin(admin.ModelAdmin):
    list_display = ('id',)


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ('id',)


@admin.register(ScoreDetail)
class ScoreDetailAdmin(admin.ModelAdmin):
    list_display = ('id',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id',)


admin.site.site_header = "HireBridge Administration"
admin.site.site_title = "HireBridge Admin"
admin.site.index_title = "Resume Screening Management"
