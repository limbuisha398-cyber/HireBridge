
from io import BytesIO
from html import escape

from django.contrib import admin
from django.http import HttpResponse

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, PageBreak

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

from .cv_pdf import resume_to_data, build_cv_story


# =========================================================
# CHANGE RESUME NAME TO CV IN DJANGO ADMIN
# =========================================================

Resume._meta.verbose_name = "CV"
Resume._meta.verbose_name_plural = "CVs"


# =========================================================
# COMMON FUNCTION: GET RANKED CANDIDATES
# =========================================================

def get_ranked_candidates():

    scores = (
        CVScore.objects
        .select_related("resume__user__user")
        .order_by("-score", "-scored_date")
    )

    ranked_candidates = []
    used_resumes = set()

    for cv_score in scores:

        resume = cv_score.resume

        # Avoid showing the same CV more than once
        if resume.id in used_resumes:
            continue

        used_resumes.add(resume.id)
        ranked_candidates.append(cv_score)

    return ranked_candidates


# =========================================================
# COMMON FUNCTION: GET CANDIDATE NAME
# =========================================================

def get_candidate_name(cv_score):

    try:
        profile = cv_score.resume.user
        user = profile.user

        return user.get_full_name() or user.username

    except (AttributeError, TypeError):
        return "Unknown Candidate"


# =========================================================
# CV SCORE ADMIN
# =========================================================

class CVScoreAdmin(admin.ModelAdmin):

    # ID is hidden. Resume is displayed as CV.
    list_display = (
        "cv",
        "score",
        "scored_date",
    )

    list_display_links = ("cv",)

    ordering = ("-score",)

    search_fields = (
        "resume__title",
        "resume__user__user__username",
        "resume__user__user__email",
    )

    list_filter = ("scored_date",)

    actions = (
        "generate_top_5_report",
        "download_top_5_pdf",
        "generate_candidate_ranking_report",
    )

    # Display Resume as CV
    @admin.display(description="CV", ordering="resume__title")
    def cv(self, obj):

        if obj.resume:
            return obj.resume.title

        return "No CV"


    # =====================================================
    # ACTION 1: TOP 5 CANDIDATE REPORT
    # =====================================================

    @admin.action(description="Generate Top 5 Candidate Report")
    def generate_top_5_report(self, request, queryset):

        candidates = get_ranked_candidates()[:5]

        rows = ""

        for rank, candidate in enumerate(candidates, start=1):

            name = escape(get_candidate_name(candidate))
            cv_title = escape(candidate.resume.title)
            score = escape(str(candidate.score))

            rows += f"""
                <tr>
                    <td>{rank}</td>
                    <td>{name}</td>
                    <td>{cv_title}</td>
                    <td>{score}</td>
                </tr>
            """

        if not candidates:
            rows = """
                <tr>
                    <td colspan="4">No candidate scores found.</td>
                </tr>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Top 5 Candidate Report</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 35px;
                }}

                h1 {{
                    text-align: center;
                    color: #1F4E79;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 25px;
                }}

                th, td {{
                    border: 1px solid #999;
                    padding: 12px;
                    text-align: left;
                }}

                th {{
                    background-color: #1F4E79;
                    color: white;
                }}
            </style>
        </head>

        <body>

            <h1>HIREBRIDGE</h1>
            <h2 style="text-align:center;">
                Top 5 Candidate Report
            </h2>

            <table>
                <tr>
                    <th>Rank</th>
                    <th>Candidate Name</th>
                    <th>CV Title</th>
                    <th>Score</th>
                </tr>

                {rows}

            </table>

        </body>
        </html>
        """

        return HttpResponse(html)


    # =====================================================
    # ACTION 2: DOWNLOAD TOP 5 CANDIDATE PDF
    # Uses the same CV layout as individual CV downloads.
    # =====================================================

    @admin.action(description="Download Top 5 Candidate PDF")
    def download_top_5_pdf(self, request, queryset):

        candidates = get_ranked_candidates()[:5]

        if not candidates:

            self.message_user(
                request,
                "No candidate scores are available.",
                level="warning",
            )

            return None

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=16 * mm,
            bottomMargin=16 * mm,
        )

        story = []

        for index, cv_score in enumerate(candidates):

            resume = cv_score.resume
            profile = resume.user
            user = profile.user

            # Get CV information using existing PDF helper
            data = resume_to_data(
                resume,
                profile,
                user,
            )

            # Use the same layout as individual CV PDF
            story.extend(build_cv_story(data))

            # Start the next candidate on a new page
            if index < len(candidates) - 1:
                story.append(PageBreak())

        document.build(story)

        pdf = buffer.getvalue()
        buffer.close()

        response = HttpResponse(
            pdf,
            content_type="application/pdf",
        )

        response["Content-Disposition"] = (
            'attachment; filename="HireBridge_Top_5_Candidates.pdf"'
        )

        return response


    # =====================================================
    # ACTION 3: CANDIDATE RANKING REPORT
    # =====================================================

    @admin.action(description="Generate Candidate Ranking Report")
    def generate_candidate_ranking_report(self, request, queryset):

        candidates = get_ranked_candidates()

        rows = ""

        for rank, candidate in enumerate(candidates, start=1):

            name = escape(get_candidate_name(candidate))
            cv_title = escape(candidate.resume.title)
            score = escape(str(candidate.score))

            rows += f"""
                <tr>
                    <td>{rank}</td>
                    <td>{name}</td>
                    <td>{cv_title}</td>
                    <td>{score}</td>
                </tr>
            """

        if not candidates:
            rows = """
                <tr>
                    <td colspan="4">No candidate scores found.</td>
                </tr>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Candidate Ranking Report</title>

            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 35px;
                }}

                h1 {{
                    text-align: center;
                    color: #1F4E79;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 25px;
                }}

                th, td {{
                    border: 1px solid #999;
                    padding: 12px;
                    text-align: left;
                }}

                th {{
                    background-color: #1F4E79;
                    color: white;
                }}
            </style>

        </head>

        <body>

            <h1>HIREBRIDGE</h1>

            <h2 style="text-align:center;">
                Candidate Ranking Report
            </h2>

            <table>

                <tr>
                    <th>Rank</th>
                    <th>Candidate Name</th>
                    <th>CV Title</th>
                    <th>Score</th>
                </tr>

                {rows}

            </table>

        </body>
        </html>
        """

        return HttpResponse(html)


# =========================================================
# REGISTER ALL MODELS
# =========================================================

# First, ensure CVScore uses the custom admin above.
# Unregistering first prevents the AlreadyRegistered error.

if admin.site.is_registered(CVScore):
    admin.site.unregister(CVScore)

admin.site.register(CVScore, CVScoreAdmin)


# Register the remaining 15 models.
# Do not register CVScore again.

other_models = [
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
    Suggestion,
    ScoreDetail,
    Application,
]

for model in other_models:

    if not admin.site.is_registered(model):
        admin.site.register(model)


# =========================================================
# ADMIN PANEL HEADINGS
# =========================================================

admin.site.site_header = "HireBridge Administration"
admin.site.site_title = "HireBridge Admin"
admin.site.index_title = "Resume Screening Management"


# ===== List मा user को नाम र विवरण देखाउने =====

def full_name(user):
    return user.get_full_name() or user.username


def add_name_column(model, path, fields):
    # path: यो model बाट User सम्म पुग्ने बाटो
    def candidate(self, obj):
        user = obj
        for part in path.split("__"):
            user = getattr(user, part)
        return full_name(user)

    candidate.short_description = "Name"
    candidate.admin_order_field = f"{path}__username"

    options = {
        "candidate": candidate,
        "list_display": ("candidate",) + fields,
        "list_select_related": (path,),
        "search_fields": (
            f"{path}__username",
            f"{path}__first_name",
            f"{path}__last_name",
        ),
    }
    admin.site.unregister(model)
    admin.site.register(model, type(f"{model.__name__}Admin", (admin.ModelAdmin,), options))


RESUME = "resume__user__user"
SCORE = "cv_score__resume__user__user"

add_name_column(Education, RESUME, ("degree", "institution", "start_date", "end_date"))
add_name_column(Skill, RESUME, ("skill_name", "skill_level"))
add_name_column(Certification, RESUME, ("certification_name", "issuing_organization", "issue_date"))
add_name_column(Project, RESUME, ("project_name", "technologies_used"))
add_name_column(WorkExperience, RESUME, ("job_title", "company_name", "start_date", "end_date"))
add_name_column(CVUpload, RESUME, ("file_name", "upload_date"))
add_name_column(Resume, "user__user", ("title", "status", "date_created"))
add_name_column(Application, "user__user", ("position", "status", "application_date"))
add_name_column(UserPhone, "user_profile__user", ("phone_number",))
add_name_column(AdminPhone, "admin_profile__user", ("phone_number",))
add_name_column(ScoreDetail, SCORE, ("criteria", "obtained_score"))
add_name_column(Suggestion, SCORE, ("suggestion_text", "suggestion_date"))
