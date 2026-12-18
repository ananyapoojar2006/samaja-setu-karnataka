

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        CITIZEN = "citizen", "Citizen"
        UNIVERSITY = "university", "University"
        INDUSTRY = "industry", "Industry partner"
        GOVERNMENT = "government", "Government department"
        LOCAL_BODY = "local_body", "Panchayat / Urban Local Body"
        ADMIN = "admin", "Admin"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CITIZEN
    )

    phone = models.CharField(max_length=15, blank=True)
    district = models.CharField(max_length=80, blank=True)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN

        super().save(*args, **kwargs)


# --------------------------------------------------
# ORGANISATION REGISTRATION AND VERIFICATION
# --------------------------------------------------

class OrganisationProfile(models.Model):

    class OrganisationType(models.TextChoices):
        UNIVERSITY = "university", "University"
        INDUSTRY = "industry", "Industry"
        GOVERNMENT = "government", "Government department"
        LOCAL_BODY = "local_body", "Panchayat / Urban Local Body"

    class VerificationStatus(models.TextChoices):
        PENDING = "pending", "Pending verification"
        UNDER_REVIEW = "under_review", "Under review"
        VERIFIED = "verified", "Verified"
        REJECTED = "rejected", "Rejected"

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="organisation_profile"
    )

    organisation_type = models.CharField(
        max_length=20,
        choices=OrganisationType.choices
    )
    PARTNER_KINDS = [
        ("industry", "Industry"), ("startup", "Startup"),
        ("msme", "MSME"), ("csr", "CSR organisation"),
    ]
    partner_kind = models.CharField(max_length=20, choices=PARTNER_KINDS, default="industry")

    organisation_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, blank=True)
    official_email = models.EmailField()
    website = models.URLField(blank=True)
    address = models.TextField()
    district = models.CharField(max_length=80)

    contact_person = models.CharField(max_length=120)
    contact_phone = models.CharField(max_length=15)

    department_name = models.CharField(
        max_length=150,
        blank=True,
        help_text="For government accounts, enter the department name."
    )

    expertise = models.TextField(
        blank=True,
        help_text="For universities: areas of expertise. For industries: support areas."
    )

    verification_document = models.FileField(
        upload_to="organisation_verification/%Y/%m/"
    )

    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING
    )

    admin_note = models.TextField(blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    reviewed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="organisation_reviews"
    )

    class Meta:
        ordering = ["-submitted_at"]
        verbose_name = "Organisation verification"
        verbose_name_plural = "Organisation verifications"

    def __str__(self):
        return (
            f"{self.organisation_name} "
            f"({self.get_verification_status_display()})"
        )
