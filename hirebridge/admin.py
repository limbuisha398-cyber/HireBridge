from django.contrib import admin
from .models import (
    UserProfile, UserPhone, AdminProfile, AdminPhone, Resume, Education,
    Skill, WorkExperience, Project, Certification, CVUpload, CVScore,
    Suggestion, ScoringCriteria, ScoreDetail, Application,
)

admin.site.site_header = "HireBridge Admin"
admin.site.site_title = "HireBridge"
admin.site.index_title = "Dashboard"
admin.site.site_url = "/report/"   # "View site" opens the report
admin.site.index_template = "hirebridge/admin_index.html"

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'position', 'status', 'application_date')
    list_editable = ('status',)
    list_filter = ('status',)
    search_fields = ('user__user__username', 'position')


@admin.register(CVScore)
class CVScoreAdmin(admin.ModelAdmin):
    list_display = ('resume', 'score', 'scored_date')
    ordering = ('-score',)


@admin.register(ScoreDetail)
class ScoreDetailAdmin(admin.ModelAdmin):
    list_display = ('name', 'criteria', 'obtained_score')
    list_filter = ('criteria',)
    search_fields = ('cv_score__resume__user__user__username',)
    ordering = ('-obtained_score',)

    @admin.display(description='Name')
    def name(self, obj):
        return obj.cv_score.resume.user


admin.site.register([
    UserProfile, UserPhone, AdminProfile, AdminPhone, Resume, Education,
    Skill, WorkExperience, Project, Certification, CVUpload,
    Suggestion, ScoringCriteria,
])