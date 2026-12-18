
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from universities.models import Proposal
from notifications.services import notify, notify_role

from .models import Project, ProjectUpdate
from .forms import ProjectForm, ProjectUpdateForm


@role_required("university")
def create_project(request, proposal_id):
    university = getattr(request.user, "university", None)

    if not university:
        raise PermissionDenied

    proposal = get_object_or_404(
        Proposal,
        pk=proposal_id,
        status="approved",
        team__university=university,
    )

    if hasattr(proposal, "project"):
        messages.info(request, "A project already exists for this proposal.")
        return redirect("university_dashboard")

    form = ProjectForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.proposal = proposal
        project.status = Project.Status.PLANNED
        project.progress = 0
        project.save()

        messages.success(request, "Project created successfully.")
        return redirect("university_dashboard")

    return render(request, "projects/create_project.html", {
        "form": form,
        "proposal": proposal,
    })


@role_required("university")
def update_project(request, project_id):
    university = getattr(request.user, "university", None)

    if not university:
        raise PermissionDenied

    project = get_object_or_404(
        Project,
        pk=project_id,
        proposal__team__university=university,
    )

    form = ProjectUpdateForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        update = form.save(commit=False)
        update.project = project
        update.updated_by = request.user
        update.save()

        project.progress = update.progress
        project.status = update.status

        if (
            update.status == Project.Status.COMPLETED
            and update.progress == 100
        ):
            project.actual_completion_date = timezone.now().date()
            project.completion_approval_status = (
                Project.ApprovalStatus.PENDING
            )
        elif update.status != Project.Status.COMPLETED:
            project.actual_completion_date = None
            project.completion_approval_status = (
                Project.ApprovalStatus.NOT_SUBMITTED
            )

        project.save()

        notify_role(
            "admin",
            f"Project '{project.proposal.title}' was updated to "
            f"{project.progress}% progress ({project.get_status_display()}).",
            reverse("project_admin_monitor"),
        )

        messages.success(request, "Project progress updated successfully.")
        return redirect("university_dashboard")

    return render(request, "projects/update_project.html", {
        "form": form,
        "project": project,
    })


@role_required("admin")
def admin_monitor(request):
    projects = Project.objects.select_related(
        "proposal__team__university",
        "proposal__team__challenge",
    ).prefetch_related("updates")

    return render(request, "projects/admin_monitor.html", {
        "projects": projects,
    })


@role_required("admin")
def admin_completion_review(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related(
            "proposal__team__university",
            "proposal__team__challenge",
        ).prefetch_related("updates"),
        pk=project_id,
    )

    # Make existing completed demo projects eligible for review.
    if (
        project.progress == 100
        and project.status == Project.Status.COMPLETED
        and project.completion_approval_status
        == Project.ApprovalStatus.NOT_SUBMITTED
    ):
        project.completion_approval_status = (
            Project.ApprovalStatus.PENDING
        )
        project.save(update_fields=["completion_approval_status"])

    latest_update = project.updates.first()

    return render(request, "projects/admin_completion_review.html", {
        "project": project,
        "latest_update": latest_update,
    })


@role_required("admin")
@require_POST
def admin_completion_decide(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related(
            "proposal__team__university",
        ),
        pk=project_id,
    )

    decision = request.POST.get("decision")
    note = request.POST.get("admin_review_note", "").strip()

    if (
        project.progress < 100
        or project.status != Project.Status.COMPLETED
    ):
        messages.error(
            request,
            "This project has not reached 100% completion."
        )
        return redirect("project_admin_monitor")

    # Support existing demo projects created before approval was added.
    if (
        project.completion_approval_status
        == Project.ApprovalStatus.NOT_SUBMITTED
    ):
        project.completion_approval_status = (
            Project.ApprovalStatus.PENDING
        )

    if decision == "approve":
        project.completion_approval_status = (
            Project.ApprovalStatus.APPROVED
        )
        message = (
            f"Your project '{project.proposal.title}' completion "
            "has been approved by the administrator."
        )

    elif decision == "return":
        project.completion_approval_status = (
            Project.ApprovalStatus.CHANGES_REQUESTED
        )
        message = (
            f"The administrator has requested changes to "
            f"'{project.proposal.title}'."
        )

    else:
        messages.error(request, "Invalid decision.")
        return redirect(
            "project_completion_review",
            project_id=project.pk,
        )

    project.admin_review_note = note
    project.reviewed_by = request.user
    project.reviewed_at = timezone.now()
    project.save()

    coordinator = project.proposal.team.university.coordinator

    notify(
        coordinator,
        message + (f" Admin note: {note}" if note else ""),
        reverse("university_dashboard"),
    )

    messages.success(
        request,
        "Project completion decision saved successfully."
    )

    return redirect("project_admin_monitor")
