from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from challenges.models import Challenge
from notifications.services import notify
from .models import Proposal, RoomMessage

def visible(user):
    q = Proposal.objects.select_related("team__challenge", "team__university").order_by("-created_at")
    if user.role == "admin":
        return q
    if user.role == "government":
        return q.filter(status="approved")
    if user.role == "university":
        return q.filter(team__university__coordinator=user)
    if user.role == "industry":
        return q.filter(status="approved", offers__partner__user=user).distinct()
    raise PermissionDenied

@login_required
def workspace(request):
    return render(request, "hub/list.html", {"proposals": visible(request.user)})

@login_required
def room(request, pk):
    p = get_object_or_404(visible(request.user), pk=pk)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        decision = request.POST.get("decision")
        if decision in ("sanctioned", "declined") and request.user.role == "government" and p.status == "approved":
            p.gov_status, p.gov_note = decision, text
            p.save(update_fields=["gov_status", "gov_note"])
            if p.team.university.coordinator:
                notify(p.team.university.coordinator, f"Government {decision}: {p.title}"[:255], f"/workspace/{p.pk}/")
            messages.success(request, "Decision recorded.")
        elif text:
            RoomMessage.objects.create(proposal=p, user=request.user, text=text)
        return redirect("room", pk=pk)
    return render(request, "hub/room.html", {"p": p})

@login_required
@require_POST
def message_delete(request, pk):
    m = get_object_or_404(RoomMessage, pk=pk)
    if request.user != m.user and request.user.role != "admin":
        raise PermissionDenied
    m.delete()
    return redirect("room", pk=m.proposal_id)

@login_required
@require_POST
def challenge_delete(request, pk):
    c = get_object_or_404(Challenge, pk=pk)
    owner = c.submitted_by == request.user and c.status in ("submitted", "review")
    if not (owner or request.user.role == "admin"):
        raise PermissionDenied
    c.delete()
    messages.success(request, "Problem report deleted.")
    return redirect("home" if request.user.role == "admin" else "my_challenges")
