
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.urls import reverse

from accounts.decorators import role_required
from challenges.models import Challenge
from .forms import ProposalForm, TeamForm
from .models import Proposal, Team, University
from lifecycle.services import change_status
from notifications.services import notify, notify_role


def _my_university(user):
    return getattr(user, "university", None)


@role_required("university")
def dashboard(request):
    university = _my_university(request.user)
    challenges = []

    if university and university.invitation_status == University.InvitationStatus.ACCEPTED:
        challenges = university.challenges.prefetch_related(
            "teams__proposals__offers__partner"
        )

    return render(
        request,
        "universities/dashboard.html",
        {
            "university": university,
            "challenges": challenges,
        }
    )


@role_required("university")
@require_POST
def invitation_decide(request):
    university = _my_university(request.user)

    if not university:
        raise PermissionDenied

    if university.invitation_status != University.InvitationStatus.PENDING:
        messages.info(request, "There is no pending invitation to respond to.")
        return redirect("university_dashboard")

    decision = request.POST.get("decision")

    if decision == "accept":
        university.invitation_status = University.InvitationStatus.ACCEPTED
        message = f"{university.name} has accepted the university invitation."
        messages.success(request, "You accepted the university invitation.")

    elif decision == "reject":
        university.invitation_status = University.InvitationStatus.REJECTED
        message = f"{university.name} has rejected the university invitation."
        messages.warning(request, "You rejected the university invitation.")

    else:
        messages.error(request, "Invalid invitation decision.")
        return redirect("university_dashboard")

    university.responded_at = timezone.now()
    university.save(update_fields=["invitation_status", "responded_at"])

    notify_role(
        "admin",
        message
    )

    return redirect("university_dashboard")


@role_required("university")
def team_create(request, challenge_id):
    university = _my_university(request.user)

    if not university or university.invitation_status != University.InvitationStatus.ACCEPTED:
        raise PermissionDenied

    challenge = get_object_or_404(Challenge, pk=challenge_id)

    if challenge.assigned_university_id != university.pk:
        raise PermissionDenied

    form = TeamForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        team = form.save(commit=False)
        team.challenge, team.university = challenge, university
        team.save()
        messages.success(request, "Team created. Now submit a proposal.")
        return redirect("proposal_create", team_id=team.pk)

    return render(
        request,
        "universities/form.html",
        {"form": form, "heading": f"New team for: {challenge.title}"}
    )


@role_required("university")
def proposal_create(request, team_id):
    university = _my_university(request.user)

    if not university or university.invitation_status != University.InvitationStatus.ACCEPTED:
        raise PermissionDenied

    team = get_object_or_404(Team, pk=team_id)

    if team.university_id != university.pk:
        raise PermissionDenied

    form = ProposalForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        proposal = form.save(commit=False)
        proposal.team = team
        proposal.save()
        notify_role(
            "admin",
            f"University {university.name} submitted proposal '{proposal.title}' for challenge '{team.challenge.title}'.",
            reverse("proposals_review"),
        )
        messages.success(request, "Proposal submitted for approval.")
        return redirect("university_dashboard")

    return render(
        request,
        "universities/form.html",
        {"form": form, "heading": f"Proposal by team: {team.name}"}
    )


@role_required("admin")
def proposals_review(request):
    items = Proposal.objects.filter(
        status="submitted"
    ).select_related("team__challenge", "team__university")

    return render(request, "universities/review.html", {"items": items})


@role_required("admin")
@require_POST
def proposal_decide(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    challenge = proposal.team.challenge

    if request.POST.get("decision") == "approve":
        proposal.status = "approved"

        if challenge.status == "routed":
            change_status(
                challenge,
                "in_progress",
                request.user,
                "Proposal approved"
            )

        messages.success(request, "Proposal approved.")

    else:
        proposal.status = "returned"
        messages.info(request, "Proposal returned with comment.")

    proposal.comment = request.POST.get("comment", "")
    proposal.save()

    notify(
        proposal.team.university.coordinator,
        f"Your proposal '{proposal.title}' was {proposal.get_status_display().lower()}.",
        reverse("university_dashboard")
    )
    if proposal.status == "approved":
        notify_role(
            "government",
            f"Approved university proposal '{proposal.title}' is ready for government review.",
            "/accounts/organisations/government/dashboard/",
        )

    return redirect("proposals_review")
