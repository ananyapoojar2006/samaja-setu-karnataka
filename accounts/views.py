
from django.contrib import messages
from django.contrib.auth import login, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from universities.models import University, Proposal
from industry.models import Partner, Offer
from notifications.services import notify, notify_role

from .decorators import role_required
from .forms import (
    RegisterForm,
    OrganisationRegistrationForm,
    OrganisationDecisionForm,
)
from .models import OrganisationProfile

from challenges.models import Challenge
from lifecycle.models import Outcome


# --------------------------------------------------
# PUBLIC ACCESS AND ROLE SELECTION
# --------------------------------------------------

def registration_portal(request):
    return render(request, "accounts/registration_portal.html")


def login_portal(request):
    return render(request, "accounts/login_portal.html")


def _role_home(user):
    if user.is_superuser or user.role == "admin":
        return "admin_dashboard"

    if user.role == "university":
        return "university_dashboard"

    if user.role == "industry":
        return "industry_org_dashboard"

    if user.role == "government":
        return "government_org_dashboard"

    if user.role == "local_body":
        return "local_body_org_dashboard"

    return "home"


def role_login(request, role):
    allowed = {"citizen", "admin"}

    if role not in allowed:
        raise PermissionDenied

    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        user = form.get_user()

        permitted = (
            user.is_superuser or user.role == "admin"
        ) if role == "admin" else user.role == "citizen"

        if not permitted:
            messages.error(
                request,
                "This account does not have access to the selected login. "
                "Choose the correct account type."
            )
        else:
            login(request, user)

            next_url = (
                request.POST.get("next")
                or request.GET.get("next")
            )

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                {request.get_host()}
            ):
                return redirect(next_url)

            return redirect(_role_home(user))

    return render(
        request,
        "accounts/role_login.html",
        {
            "form": form,
            "role": role,
            "role_label": (
                "Administrator"
                if role == "admin"
                else "Citizen"
            ),
        }
    )


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@role_required("admin")
def admin_dashboard(request):
    pending_profiles = OrganisationProfile.objects.filter(
        verification_status="pending"
    ).count()

    challenges = Challenge.objects.filter(
        duplicate_of__isnull=True
    )

    context = {
        "pending_profiles": pending_profiles,
        "total_challenges": challenges.count(),
        "open_challenges": challenges.exclude(
            status__in=["implemented", "rejected"]
        ).count(),
        "total_universities": University.objects.count(),
        "total_partners": Partner.objects.count(),
        "pending_proposals": Proposal.objects.filter(
            status="submitted"
        ).count(),
        "total_offers": Offer.objects.count(),
    }

    return render(
        request,
        "accounts/admin_dashboard.html",
        context
    )


# --------------------------------------------------
# CITIZEN REGISTRATION
# --------------------------------------------------

def register(request):
    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)

        messages.success(
            request,
            "Welcome! Your account is ready."
        )

        return redirect("home")

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


# --------------------------------------------------
# UNIVERSITY / INDUSTRY / GOVERNMENT REGISTRATION
# --------------------------------------------------

def organisation_register(request, organisation_type):

    allowed = {
        choice[0]
        for choice in OrganisationProfile.OrganisationType.choices
    }

    if organisation_type not in allowed:
        raise PermissionDenied

    form = OrganisationRegistrationForm(
        request.POST or None,
        request.FILES or None,
        organisation_type=organisation_type
    )

    if request.method == "POST" and form.is_valid():

        profile = form.save()

        # Notify all administrators about new registration
        notify_role(
            "admin",
            f"New {profile.get_organisation_type_display()} registration: "
            f"{profile.organisation_name}. "
            f"Please review and verify this organisation.",
            reverse(
                "organisation_verification_detail",
                kwargs={"pk": profile.pk}
            )
        )

        messages.success(
            request,
            "Registration submitted. Your account is inactive "
            "until an admin verifies your organisation."
        )

        return render(
            request,
            "accounts/registration_submitted.html",
            {"profile": profile}
        )

    return render(
        request,
        "accounts/organisation_register.html",
        {
            "form": form,
            "organisation_type": organisation_type,
            "organisation_label": dict(
                OrganisationProfile.OrganisationType.choices
            )[organisation_type],
        }
    )


# --------------------------------------------------
# ADMIN: ORGANISATION VERIFICATION QUEUE
# --------------------------------------------------

@role_required("admin")
def organisation_verification_queue(request):

    profiles = OrganisationProfile.objects.select_related(
        "user",
        "reviewed_by"
    )

    status = request.GET.get("status")

    if status in dict(
        OrganisationProfile.VerificationStatus.choices
    ):
        profiles = profiles.filter(
            verification_status=status
        )

    return render(
        request,
        "accounts/organisation_verification_queue.html",
        {
            "profiles": profiles,
            "statuses": OrganisationProfile.VerificationStatus.choices,
            "selected_status": status or "",
            "total_count": OrganisationProfile.objects.count(),
            "pending_count": OrganisationProfile.objects.filter(
                verification_status="pending"
            ).count(),
            "review_count": OrganisationProfile.objects.filter(
                verification_status="under_review"
            ).count(),
            "verified_count": OrganisationProfile.objects.filter(
                verification_status="verified"
            ).count(),
        }
    )


# --------------------------------------------------
# ADMIN: VIEW ORGANISATION DETAILS
# --------------------------------------------------

@role_required("admin")
def organisation_verification_detail(request, pk):

    profile = get_object_or_404(
        OrganisationProfile.objects.select_related(
            "user",
            "reviewed_by"
        ),
        pk=pk
    )

    form = OrganisationDecisionForm(
        initial={
            "decision": profile.verification_status,
            "admin_note": profile.admin_note,
        }
    )

    return render(
        request,
        "accounts/organisation_verification_detail.html",
        {
            "profile": profile,
            "form": form,
        }
    )


# --------------------------------------------------
# ADMIN: APPROVE / REJECT / MARK UNDER REVIEW
# --------------------------------------------------

@role_required("admin")
@require_POST
def organisation_verification_decide(request, pk):

    profile = get_object_or_404(
        OrganisationProfile,
        pk=pk
    )

    form = OrganisationDecisionForm(request.POST)

    if not form.is_valid():
        messages.error(
            request,
            "Please select a valid decision."
        )

        return redirect(
            "organisation_verification_detail",
            pk=pk
        )

    decision = form.cleaned_data["decision"]

    profile.verification_status = decision
    profile.admin_note = form.cleaned_data["admin_note"]
    profile.reviewed_at = timezone.now()
    profile.reviewed_by = request.user

    profile.save()

    user = profile.user

    # Activate account only after approval
    user.is_active = (
        decision == OrganisationProfile.VerificationStatus.VERIFIED
    )

    user.save(update_fields=["is_active"])

    # --------------------------------------------------
    # APPROVED ORGANISATIONS
    # --------------------------------------------------

    if decision == OrganisationProfile.VerificationStatus.VERIFIED:

        # UNIVERSITY APPROVAL
        if (
            profile.organisation_type
            == OrganisationProfile.OrganisationType.UNIVERSITY
        ):

            University.objects.update_or_create(
                coordinator=user,
                defaults={
                    "name": profile.organisation_name,
                    "district": profile.district,
                    "expertise": profile.expertise,
                    "contact_email": profile.official_email,
                },
            )

            notify(
                user,
                f"Congratulations! Your university registration "
                f"for {profile.organisation_name} has been approved "
                f"by the administrator. You can now access "
                f"your university dashboard.",
                reverse("university_dashboard")
            )

        # INDUSTRY APPROVAL
        elif (
            profile.organisation_type
            == OrganisationProfile.OrganisationType.INDUSTRY
        ):

            Partner.objects.update_or_create(
                user=user,
                defaults={
                    "org_name": profile.organisation_name,
                    "focus": profile.expertise,
                    "partner_type": profile.partner_kind,
                },
            )

            notify(
                user,
                f"Congratulations! Your industry registration "
                f"for {profile.organisation_name} has been approved "
                f"by the administrator. You can now access your "
                f"industry dashboard and submit offers for "
                f"university proposals.",
                reverse("industry_org_dashboard")
            )

        # GOVERNMENT APPROVAL
        elif (
            profile.organisation_type
            == OrganisationProfile.OrganisationType.GOVERNMENT
        ):

            notify(
                user,
                f"Congratulations! Your government organisation "
                f"{profile.organisation_name} has been approved "
                f"by the administrator. You can now access "
                f"your government dashboard.",
                reverse("government_org_dashboard")
            )

        # LOCAL PANCHAYAT APPROVAL
        elif (
            profile.organisation_type
            == OrganisationProfile.OrganisationType.LOCAL_BODY
        ):

            notify(
                user,
                f"Congratulations! Your local panchayat "
                f"{profile.organisation_name} has been approved "
                f"by the administrator. You can now access "
                f"your local body dashboard.",
                reverse("local_body_org_dashboard")
            )

        messages.success(
            request,
            f"{profile.organisation_name} has been verified and activated."
        )

    # --------------------------------------------------
    # UNDER REVIEW
    # --------------------------------------------------

    elif decision == OrganisationProfile.VerificationStatus.UNDER_REVIEW:

        messages.info(
            request,
            f"{profile.organisation_name} has been marked under review."
        )

    # --------------------------------------------------
    # REJECT ORGANISATION
    # --------------------------------------------------

    else:

        notify(
            user,
            f"Your registration for {profile.organisation_name} "
            f"was rejected by the administrator. "
            f"Reason: {profile.admin_note or 'No reason provided.'}",
            ""
        )

        messages.warning(
            request,
            f"{profile.organisation_name} was rejected. "
            "The account remains inactive."
        )

    return redirect("organisation_verification_queue")


# --------------------------------------------------
# COMMON ORGANISATION PORTAL
# --------------------------------------------------

def organisation_portal(request):
    return render(
        request,
        "accounts/organisation_portal.html"
    )


# --------------------------------------------------
# ORGANISATION LOGIN
# --------------------------------------------------

def organisation_login(request, organisation_type):

    allowed_types = [
        OrganisationProfile.OrganisationType.UNIVERSITY,
        OrganisationProfile.OrganisationType.INDUSTRY,
        OrganisationProfile.OrganisationType.GOVERNMENT,
        OrganisationProfile.OrganisationType.LOCAL_BODY,
    ]

    if organisation_type not in allowed_types:
        raise PermissionDenied

    if request.method == "POST":

        username = request.POST.get(
            "username", ""
        ).strip()

        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:

            existing_user = get_user_model().objects.filter(
                username__iexact=username
            ).first()

            if existing_user and not existing_user.is_active:
                messages.error(
                    request,
                    "Your organisation account is awaiting admin approval."
                )
            else:
                messages.error(
                    request,
                    "Invalid username or password."
                )

        elif user.role != organisation_type:

            messages.error(
                request,
                "This account does not belong to the selected organisation type."
            )

        else:
            login(request, user)

            if organisation_type == "university":
                return redirect("university_dashboard")

            elif organisation_type == "industry":
                return redirect("industry_org_dashboard")

            elif organisation_type == "government":
                return redirect("government_org_dashboard")

            return redirect("local_body_org_dashboard")

    return render(
        request,
        "accounts/organisation_login.html",
        {
            "organisation_type": organisation_type,
            "organisation_label": dict(
                OrganisationProfile.OrganisationType.choices
            )[organisation_type],
        }
    )


# --------------------------------------------------
# UNIVERSITY DASHBOARD
# --------------------------------------------------

@role_required("university")
def university_org_dashboard(request):

    # Keep the legacy URL working
    # Send coordinators to the full university workspace.

    return redirect("university_dashboard")


# --------------------------------------------------
# INDUSTRY DASHBOARD
# --------------------------------------------------

@role_required("industry")
def industry_org_dashboard(request):

    profile = get_object_or_404(
        OrganisationProfile,
        user=request.user,
        verification_status="verified"
    )

    partner = getattr(
        request.user,
        "partner",
        None
    )

    offers = (
        partner.offers.all()
        if partner
        else Offer.objects.none()
    )

    return render(
        request,
        "accounts/industry_dashboard.html",
        {
            "profile": profile,
            "offer_count": offers.count(),
            "accepted_count": offers.filter(
                status="accepted"
            ).count(),
        }
    )


# --------------------------------------------------
# GOVERNMENT DASHBOARD
# --------------------------------------------------

@role_required("government")
def government_org_dashboard(request):

    profile = get_object_or_404(
        OrganisationProfile,
        user=request.user,
        verification_status="verified"
    )

    proposals = Proposal.objects.filter(
        status="approved"
    ).select_related(
        "team__challenge",
        "team__university"
    ).order_by("-created_at")

    challenges = Challenge.objects.filter(
        duplicate_of__isnull=True
    )

    from projects.models import Project
    from lifecycle.models import Outcome

    context = {
        "profile": profile,
        "proposals": proposals,
        "challenge_total": challenges.count(),
        "challenge_open": challenges.exclude(
            status__in=["implemented", "rejected"]
        ).count(),
        "challenge_implemented": challenges.filter(
            status="implemented"
        ).count(),
        "university_total": University.objects.count(),
        "industry_total": Partner.objects.count(),
        "project_total": Project.objects.count(),
        "beneficiaries": Outcome.objects.aggregate(
            total=Sum("beneficiaries")
        )["total"] or 0,
        "proposal_pending": proposals.filter(
            gov_status="pending"
        ).count(),
    }

    return render(
        request,
        "accounts/government_dashboard.html",
        context
    )


@role_required("government")
@require_POST
def government_proposal_decide(request, pk):

    profile = get_object_or_404(
        OrganisationProfile,
        user=request.user,
        verification_status=(
            OrganisationProfile.VerificationStatus.VERIFIED
        ),
        organisation_type=(
            OrganisationProfile.OrganisationType.GOVERNMENT
        ),
    )

    proposal = get_object_or_404(
        Proposal,
        pk=pk,
        status="approved"
    )

    decision = request.POST.get("decision")

    if decision not in ("sanctioned", "declined"):
        messages.error(
            request,
            "Choose a valid government decision."
        )

        return redirect("government_org_dashboard")

    proposal.gov_status = decision
    proposal.gov_note = request.POST.get("note", "")[:2000]

    proposal.save(
        update_fields=["gov_status", "gov_note"]
    )

    notify(
        proposal.team.university.coordinator,
        f"Government department {profile.organisation_name} "
        f"{decision} proposal '{proposal.title}'.",
        "/universities/dashboard/",
    )

    messages.success(
        request,
        f"Proposal marked {decision}."
    )

    return redirect("government_org_dashboard")


# --------------------------------------------------
# LOCAL BODY DASHBOARD
# --------------------------------------------------

@role_required("local_body")
def local_body_org_dashboard(request):

    profile = get_object_or_404(
        OrganisationProfile,
        user=request.user,
        verification_status=(
            OrganisationProfile.VerificationStatus.VERIFIED
        ),
    )

    return render(
        request,
        "accounts/local_body_dashboard.html",
        {"profile": profile}
    )
