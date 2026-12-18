
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count, Avg, Sum

from challenges.models import Challenge, Evidence, CATEGORIES
from projects.models import Project
from industry.models import Offer, Partner
from universities.models import University
from lifecycle.models import Outcome, StatusLog, IPRecord
from challenges.locations import DISTRICTS


def dashboard(request):
    districts = DISTRICTS

    return render(request, "analytics/dashboard.html", {
        "districts": districts,
        "categories": CATEGORIES,
    })


def analytics_data(request):

    # Get all original challenges
    challenges = Challenge.objects.filter(
        duplicate_of__isnull=True
    )

    # Apply district filter
    district = request.GET.get("district", "")

    if district:
        challenges = challenges.filter(district=district)

    # Apply category filter
    category = request.GET.get("category", "")

    if category:
        challenges = challenges.filter(category=category)

    # -------------------------
    # SUMMARY STATISTICS
    # -------------------------

    total = challenges.count()

    open_count = challenges.filter(
        status__in=[
            "submitted",
            "review",
            "routed",
            "in_progress",
            "pilot"
        ]
    ).count()

    implemented = challenges.filter(
        status="implemented"
    ).count()

    flagged = Evidence.objects.filter(
        challenge__in=challenges,
        verdict__in=["review", "suspicious"]
    ).values("challenge_id").distinct().count()

    # -------------------------
    # PROJECT ANALYTICS
    # -------------------------

    projects = Project.objects.filter(
        proposal__team__challenge__in=challenges
    )

    total_projects = projects.count()

    ongoing_projects = projects.filter(
        status="ongoing"
    ).count()

    completed_projects = projects.filter(
        status="completed"
    ).count()

    planned_projects = projects.filter(
        status="planned"
    ).count()

    pilot_projects = projects.filter(
        status="pilot"
    ).count()

    on_hold_projects = projects.filter(
        status="on_hold"
    ).count()

    average_progress = projects.aggregate(
        average=Avg("progress")
    )["average"] or 0

    # -------------------------
    # CHALLENGES BY CATEGORY
    # -------------------------

    category_data = (
        challenges.values("category")
        .annotate(count=Count("id"))
        .order_by("category")
    )

    # -------------------------
    # CHALLENGES BY STATUS
    # -------------------------

    status_data = (
        challenges.values("status")
        .annotate(count=Count("id"))
        .order_by("status")
    )

    # -------------------------
    # CHALLENGES BY DISTRICT
    # -------------------------

    district_data = (
        challenges.values("district")
        .annotate(count=Count("id"))
        .order_by("district")
    )

    # -------------------------
    # PHOTO VERIFICATION RESULTS
    # -------------------------

    verdict_data = (
        Evidence.objects
        .filter(challenge__in=challenges)
        .values("verdict")
        .annotate(count=Count("id"))
        .order_by("verdict")
    )

    # -------------------------
    # PROJECTS BY STATUS
    # -------------------------

    project_status_data = (
        projects.values("status")
        .annotate(count=Count("id"))
        .order_by("status")
    )

    # -------------------------
    # MAP LOCATIONS
    # -------------------------

    map_points = list(
        challenges.values(
            "id",
            "title",
            "latitude",
            "longitude",
            "category",
            "district",
            "locality",
            "status"
        )
    )

    # -------------------------
    # FUNDING, COMMUNITY OUTCOMES AND ROUTING TIME
    # -------------------------
    accepted_funding = Offer.objects.filter(
        status="accepted", kind="funding",
        proposal__team__challenge__in=challenges
    ).aggregate(total=Sum("amount"))["total"] or 0

    beneficiaries = Outcome.objects.filter(
        challenge__in=challenges
    ).aggregate(total=Sum("beneficiaries"))["total"] or 0

    route_logs = StatusLog.objects.filter(
        challenge__in=challenges, to_status="routed"
    ).select_related("challenge")
    route_days = [
        max(0, (log.changed_at - log.challenge.created_at).total_seconds() / 86400)
        for log in route_logs
    ]
    average_route_days = round(sum(route_days) / len(route_days), 2) if route_days else 0

    # -------------------------
    # RETURN JSON DATA
    # -------------------------

    return JsonResponse({

        "stats": {
            "total": total,
            "open": open_count,
            "implemented": implemented,
            "flagged": flagged,
            "avg_days_to_route": average_route_days,
            "funding": float(accepted_funding),
            "beneficiaries": beneficiaries,
            "universities_participating": University.objects.filter(invitation_status="accepted").count(),
            "industry_partners": Partner.objects.count(),
            "ip_records": IPRecord.objects.filter(challenge__in=challenges).count(),
            "startups_created": IPRecord.objects.filter(challenge__in=challenges, kind="startup").count(),

            # New project statistics
            "total_projects": total_projects,
            "ongoing_projects": ongoing_projects,
            "completed_projects": completed_projects,
            "planned_projects": planned_projects,
            "pilot_projects": pilot_projects,
            "on_hold_projects": on_hold_projects,
            "average_project_progress": round(
                float(average_progress), 2
            ),
        },

        "by_category": {
            "labels": [
                item["category"] or "Other"
                for item in category_data
            ],
            "values": [
                item["count"]
                for item in category_data
            ],
        },

        "by_status": {
            "labels": [
                item["status"]
                for item in status_data
            ],
            "values": [
                item["count"]
                for item in status_data
            ],
        },

        "by_district": {
            "labels": [
                item["district"]
                for item in district_data
            ],
            "values": [
                item["count"]
                for item in district_data
            ],
        },

        "by_verdict": {
            "labels": [
                item["verdict"]
                for item in verdict_data
            ],
            "values": [
                item["count"]
                for item in verdict_data
            ],
        },

        # New project status chart data
        "by_project_status": {
            "labels": [
                item["status"]
                for item in project_status_data
            ],
            "values": [
                item["count"]
                for item in project_status_data
            ],
        },

        "map_points": map_points,

    })
