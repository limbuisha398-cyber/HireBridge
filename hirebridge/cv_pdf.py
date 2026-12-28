
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

ACCENT = HexColor("#1F4E79")

NAME = ParagraphStyle(
    "name",
    fontName="Helvetica-Bold",
    fontSize=22,
    leading=26,
    textColor=ACCENT,
)

TITLE = ParagraphStyle(
    "title",
    fontName="Helvetica",
    fontSize=13,
    leading=17,
)

BODY = ParagraphStyle(
    "body",
    fontName="Helvetica",
    fontSize=10,
    leading=14,
)

HEAD = ParagraphStyle(
    "head",
    parent=BODY,
    fontName="Helvetica-Bold",
    fontSize=11.5,
    textColor=ACCENT,
    spaceBefore=12,
    keepWithNext=True,
)


def p(text, style=BODY):
    return Paragraph(escape(str(text)), style)


def build_cv_story(data):
    """Return the same CV layout used by individual CV downloads."""

    story = [
        p(data["name"], NAME),
        p(data.get("title", ""), TITLE),
    ]

    contact = [
        data.get(k)
        for k in ("email", "phone", "address", "link")
    ]

    story.append(
        p("  |  ".join(str(c) for c in contact if c))
    )

    def section(heading):
        story.append(p(heading.upper(), HEAD))
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.8,
                color=ACCENT,
                spaceBefore=2,
                spaceAfter=6,
            )
        )

    if data.get("summary"):
        section("Summary")
        story.append(p(data["summary"]))

    if data.get("skills"):
        section("Skills")
        story.append(p(", ".join(data["skills"])))

    for key, heading in (
        ("experience", "Work Experience"),
        ("projects", "Projects"),
        ("education", "Education"),
    ):
        if not data.get(key):
            continue

        section(heading)

        for item in data[key]:
            line = f"<b>{escape(str(item['title']))}</b>"

            if item.get("place"):
                line += f", {escape(str(item['place']))}"

            if item.get("period"):
                line += (
                    f"  <font color='#666666'>"
                    f"({escape(str(item['period']))})"
                    f"</font>"
                )

            story.append(Paragraph(line, BODY))

            for point in item.get("points", []):
                story.append(
                    Paragraph(
                        escape(str(point)),
                        BODY,
                        bulletText="•",
                    )
                )

            story.append(Spacer(1, 6))

    if data.get("certifications"):
        section("Certifications")

        for cert in data["certifications"]:
            story.append(
                Paragraph(
                    escape(str(cert)),
                    BODY,
                    bulletText="•",
                )
            )

    return story


def build_cv(output, data):
    """Build one individual CV PDF."""

    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        title=f"{data['name']} - CV",
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    doc.build(build_cv_story(data))


def fmt(d):
    return d.strftime("%b %Y") if d else ""


def period(start, end):
    if end and fmt(start) == fmt(end):
        return fmt(start)

    return f"{fmt(start)} – {fmt(end) or 'Present'}"


def lines(text):
    return [
        t.strip()
        for t in (text or "").splitlines()
        if t.strip()
    ]


def resume_to_data(resume, profile, user):
    education = []

    for e in resume.education.all():
        if e.end_date and e.end_date > date.today():
            when = f"Expected {fmt(e.end_date)}"
        else:
            when = period(e.start_date, e.end_date)

        education.append({
            "title": e.degree,
            "place": e.institution,
            "period": when,
        })

    experience = [
        {
            "title": w.job_title,
            "place": w.company_name,
            "period": period(w.start_date, w.end_date),
            "points": lines(w.description),
        }
        for w in resume.work_experience.all()
    ]

    projects = []

    for pr in resume.projects.all():
        points = lines(pr.description)

        if pr.technologies_used:
            tech = ", ".join(
                t.strip()
                for t in pr.technologies_used.split(",")
                if t.strip()
            )
            points.append(f"Technologies: {tech}")

        if pr.project_link:
            points.append(f"Link: {pr.project_link}")

        projects.append({
            "title": pr.project_name,
            "points": points,
        })

    certifications = []

    for c in resume.certifications.all():
        parts = [
            c.certification_name,
            c.issuing_organization,
            c.issue_date and f"Issued {fmt(c.issue_date)}",
            c.expiry_date and f"Expires {fmt(c.expiry_date)}",
            c.credential_id and f"ID: {c.credential_id}",
        ]

        certifications.append(
            " | ".join(str(x) for x in parts if x)
        )

    return {
        "name": user.get_full_name() or user.username,
        "title": resume.title,
        "email": user.email,
        "phone": ", ".join(
            str(ph.phone_number)
            for ph in profile.phones.all()
        ),
        "address": profile.address,
        "skills": [
            f"{s.skill_name} ({s.get_skill_level_display()})"
            for s in resume.skills.all()
        ],
        "experience": experience,
        "projects": projects,
        "education": education,
        "certifications": certifications,
    }
