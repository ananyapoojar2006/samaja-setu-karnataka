
from routing.services import process_challenge

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.db.models import Count, Q

from accounts.decorators import role_required
from .forms import ChallengeForm, ChallengeFeedbackForm, FeedbackReplyForm
from .models import (
    Challenge,
    Evidence,
    ChallengeVote,
    ChallengeFeedback,
    FeedbackReply,
    ChallengeAttachment,
    CATEGORIES,
)
from .permissions import can_view

from authenticity.services import analyse
from lifecycle.services import change_status, start_log
from notifications.services import notify_role
from projects.models import Project


def public_challenges(request):
    items = (
        Challenge.objects.filter(duplicate_of__isnull=True)
        .exclude(status__in=["submitted", "review", "rejected"])
        .annotate(vote_total=Count("votes", distinct=True))
        .select_related("assigned_university", "submitted_by")
    )

    query = request.GET.get("q", "").strip()
    district = request.GET.get("district", "")
    category = request.GET.get("category", "")
    order = request.GET.get("sort", "priority")

    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(locality__icontains=query)
        )

    if district:
        items = items.filter(district=district)

    if category:
        items = items.filter(category=category)

    items = list(items)
    max_votes = max((item.vote_total for item in items), default=0)

    for item in items:
        ai_score = max(0, min(float(item.priority_score or 0), 100))
        community_score = (
            item.vote_total / max_votes * 100
            if max_votes else 0
        )
        item.community_priority = round(
            (0.75 * ai_score) + (0.25 * community_score)
        )

    if order == "votes":
        items.sort(
            key=lambda item: (
                item.vote_total,
                item.community_priority
            ),
            reverse=True
        )
    elif order == "newest":
        items.sort(
            key=lambda item: item.created_at,
            reverse=True
        )
    else:
        items.sort(
            key=lambda item: (
                item.community_priority,
                item.vote_total,
                item.created_at
            ),
            reverse=True
        )

    from challenges.locations import DISTRICT_CHOICES

    return render(
        request,
        "challenges/public.html",
        {
            "items": items,
            "districts": DISTRICT_CHOICES,
            "categories": CATEGORIES,
            "selected_district": district,
            "selected_category": category,
            "selected_sort": order,
            "query": query,
        }
    )


@role_required("citizen", "local_body")
def challenge_create(request):
    form = ChallengeForm(
        request.POST or None,
        request.FILES or None
    )

    if request.method == "POST" and form.is_valid():
        challenge = form.save(commit=False)
        challenge.submitted_by = request.user
        challenge.save()

        # Notify all administrators about the new challenge
        notify_role(
            "admin",
            f"New problem submitted by {request.user.username}: "
            f"{challenge.title} (#{challenge.pk})",
            reverse(
                "challenge_detail",
                kwargs={"pk": challenge.pk}
            )
        )

        start_log(challenge, request.user)
        process_challenge(challenge)

        import os

        for uploaded in form.cleaned_data.get("attachments", []):
            ext = os.path.splitext(uploaded.name)[1].lower()

            file_type = (
                "image"
                if ext in {".jpg", ".jpeg", ".png"}
                else "video"
                if ext in {".mp4", ".webm"}
                else "document"
            )

            ChallengeAttachment.objects.create(
                challenge=challenge,
                file=uploaded,
                file_type=file_type,
                uploaded_by=request.user,
            )

        image = form.cleaned_data.get("image")

        if image:
            evidence = Evidence.objects.create(
                challenge=challenge,
                image=image,
                client_lat=form.cleaned_data.get("client_lat"),
                client_lon=form.cleaned_data.get("client_lon"),
            )

            analyse(
                evidence,
                challenge.latitude,
                challenge.longitude
            )

            if evidence.verdict != "verified":
                change_status(
                    challenge,
                    "review",
                    request.user,
                    f"Photo check: {evidence.get_verdict_display()} "
                    f"({evidence.trust_score}/100)"
                )

                # Notify administrators about flagged evidence
                notify_role(
                    "admin",
                    f"Evidence flagged on challenge #{challenge.pk}: "
                    f"{challenge.title}",
                    reverse("moderation_queue")
                )

                messages.warning(
                    request,
                    "Your photo needs a manual check."
                )
            else:
                messages.success(
                    request,
                    "Your challenge was submitted and the photo was verified."
                )
        else:
            messages.info(
                request,
                "Sample challenge submitted without photo evidence. "
                "It has not been verified."
            )

        return redirect(
            "challenge_detail",
            pk=challenge.pk
        )

    return render(
        request,
        "challenges/form.html",
        {"form": form}
    )


@login_required
def my_challenges(request):
    items = Challenge.objects.filter(
        submitted_by=request.user
    )

    return render(
        request,
        "challenges/mine.html",
        {"items": items}
    )


def challenge_detail(request, pk):
    challenge = get_object_or_404(
        Challenge,
        pk=pk
    )

    if not can_view(request.user, challenge):
        raise PermissionDenied

    project = (
        Project.objects
        .filter(proposal__team__challenge=challenge)
        .select_related("proposal__team__university")
        .prefetch_related("updates")
        .first()
    )

    feedback_form = ChallengeFeedbackForm()

    feedback_items = ChallengeFeedback.objects.filter(
        challenge=challenge
    ).select_related("user")

    user_has_voted = (
        ChallengeVote.objects.filter(
            challenge=challenge,
            user=request.user
        ).exists()
        if request.user.is_authenticated
        else False
    )

    return render(
        request,
        "challenges/detail.html",
        {
            "c": challenge,
            "project": project,
            "feedback_form": feedback_form,
            "feedback_items": feedback_items,
            "vote_count": challenge.votes.count(),
            "user_has_voted": user_has_voted,
        }
    )


@login_required
@require_POST
def challenge_vote(request, pk):
    challenge = get_object_or_404(
        Challenge,
        pk=pk
    )

    if not can_view(request.user, challenge):
        raise PermissionDenied

    vote, created = ChallengeVote.objects.get_or_create(
        challenge=challenge,
        user=request.user
    )

    if created:
        messages.success(
            request,
            "You upvoted this challenge."
        )
    else:
        vote.delete()
        messages.info(
            request,
            "Your upvote has been removed."
        )

    return redirect("challenge_detail", pk=pk)


@login_required
@require_POST
def challenge_feedback(request, pk):
    challenge = get_object_or_404(
        Challenge,
        pk=pk
    )

    if not can_view(request.user, challenge):
        raise PermissionDenied

    form = ChallengeFeedbackForm(request.POST)

    if form.is_valid():
        feedback = form.save(commit=False)
        feedback.challenge = challenge
        feedback.user = request.user
        feedback.save()

        messages.success(
            request,
            "Your feedback was submitted."
        )
    else:
        messages.error(
            request,
            "Please enter valid feedback."
        )

    return redirect("challenge_detail", pk=pk)


@login_required
def challenge_map(request):
    return render(
        request,
        "challenges/map.html"
    )


@login_required
def map_data(request):
    qs = (
        Challenge.objects
        .filter(duplicate_of__isnull=True)
        .exclude(status__in=["review", "rejected"])
    )

    data = [
        {
            "id": c.pk,
            "title": c.title,
            "category": c.get_category_display(),
            "status": c.get_status_display(),
            "lat": c.latitude,
            "lng": c.longitude,
            "priority": round(c.priority_score),
        }
        for c in qs
    ]

    return JsonResponse(
        {"challenges": data}
    )


@login_required
@require_POST
def challenge_feedback_delete(request, pk, feedback_id):
    challenge = get_object_or_404(
        Challenge,
        pk=pk
    )

    if not can_view(request.user, challenge):
        raise PermissionDenied

    feedback = get_object_or_404(
        ChallengeFeedback,
        pk=feedback_id,
        challenge=challenge
    )

    if (
        feedback.user != request.user
        and request.user.role != "admin"
    ):
        raise PermissionDenied

    feedback.delete()

    messages.success(
        request,
        "Feedback deleted successfully."
    )

    return redirect("challenge_detail", pk=pk)


@login_required
@require_POST
def feedback_reply(request, pk, feedback_id):
    challenge = get_object_or_404(
        Challenge,
        pk=pk
    )

    if not can_view(request.user, challenge):
        raise PermissionDenied

    feedback = get_object_or_404(
        ChallengeFeedback,
        pk=feedback_id,
        challenge=challenge
    )

    form = FeedbackReplyForm(request.POST)

    if form.is_valid():
        reply = form.save(commit=False)
        reply.feedback = feedback
        reply.user = request.user
        reply.save()

        messages.success(
            request,
            "Your reply was submitted."
        )
    else:
        messages.error(
            request,
            "Please enter a valid reply."
        )

    return redirect("challenge_detail", pk=pk)
