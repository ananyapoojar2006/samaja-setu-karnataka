
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.urls import reverse

from accounts.decorators import role_required
from challenges.models import Challenge
from universities.models import University
from notifications.services import notify

from .matchers import suggest_universities
from lifecycle.services import change_status


# --------------------------------------------------
# ADMIN: ROUTING QUEUE
# --------------------------------------------------

@role_required("admin")
def queue(request):

    waiting = Challenge.objects.filter(
        status="submitted",
        duplicate_of__isnull=True,
        assigned_university__isnull=True
    )

    rows = [
        {
            "challenge": challenge,
            "suggestions": suggest_universities(challenge)
        }
        for challenge in waiting
    ]

    return render(
        request,
        "routing/queue.html",
        {
            "rows": rows,
            "universities": University.objects.all()
        }
    )


# --------------------------------------------------
# ADMIN: ASSIGN CHALLENGE TO UNIVERSITY
# --------------------------------------------------

@role_required("admin")
@require_POST
def assign(request, pk):

    challenge = get_object_or_404(
        Challenge,
        pk=pk,
        duplicate_of__isnull=True
    )

    university = get_object_or_404(
        University,
        pk=request.POST.get("university")
    )

    # Save university assignment
    challenge.assigned_university = university

    challenge.save(
        update_fields=["assigned_university"]
    )

    # Update challenge status
    change_status(
        challenge,
        "routed",
        request.user,
        f"Routed to {university.name}"
    )

    # Notification link
    link = reverse(
        "challenge_detail",
        args=[challenge.pk]
    )

    # Notify citizen
    notify(
        challenge.submitted_by,
        f"Your challenge '{challenge.title}' "
        f"has been routed to {university.name}.",
        link
    )

    # Notify university coordinator
    if university.coordinator:

        notify(
            university.coordinator,
            f"New problem assigned to {university.name}: "
            f"'{challenge.title}'. "
            f"Please open the assigned problem, create a team "
            f"if required, and proceed with the solution.",
            link
        )

    messages.success(
        request,
        f"Challenge #{challenge.pk} successfully routed "
        f"to {university.name}. The university coordinator "
        f"has been notified."
    )

    return redirect("routing_queue")
