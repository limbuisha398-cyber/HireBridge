from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import F, OuterRef, Subquery
from django.shortcuts import render

from .models import Application, CVScore, ScoreDetail, ScoringCriteria


@staff_member_required  # admin/staff le matra kholna milcha
def admin_report(request):
    # Pratyek resume ko sabai bhanda naya score
    latest = CVScore.objects.filter(resume=OuterRef('resume')).order_by('-scored_date', '-id')

    applications = Application.objects.select_related('user__user').annotate(
        score_id=Subquery(latest.values('id')[:1]),
        total_score=Subquery(latest.values('score')[:1]),
    )

    # Criteria chhaneko bhaye tyasko score, natra total score
    selected = request.GET.get('criteria', '')
    if selected.isdecimal():
        detail = ScoreDetail.objects.filter(
            cv_score_id=OuterRef('score_id'), criteria_id=selected
        ).order_by('-id')
        applications = applications.annotate(
            rank_score=Subquery(detail.values('obtained_score')[:1])
        )
    else:
        applications = applications.annotate(rank_score=F('total_score'))

    ranked = list(applications.order_by(
        F('rank_score').desc(nulls_last=True), 'application_date'
    )[:100])

    return render(request, 'hirebridge/report.html', {
        'applications': ranked,
        'top5': [a for a in ranked if a.rank_score is not None][:5],
        'criteria_list': ScoringCriteria.objects.all(),
        'selected': selected,
    })