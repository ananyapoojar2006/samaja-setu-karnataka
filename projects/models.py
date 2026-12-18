
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Project(models.Model):

    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        ONGOING = "ongoing", "Ongoing"
        PILOT = "pilot", "Pilot"
        COMPLETED = "completed", "Completed"
        ON_HOLD = "on_hold", "On Hold"

    class ApprovalStatus(models.TextChoices):
        NOT_SUBMITTED = "not_submitted", "Not Submitted"
        PENDING = "pending", "Pending Admin Approval"
        APPROVED = "approved", "Admin Approved"
        CHANGES_REQUESTED = "changes_requested", "Changes Requested"

    proposal = models.OneToOneField(
        "universities.Proposal",
        on_delete=models.CASCADE,
        related_name="project"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED
    )

    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    completion_approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.NOT_SUBMITTED
    )

    admin_review_note = models.TextField(blank=True)

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_projects"
    )

    reviewed_at = models.DateTimeField(null=True, blank=True)

    start_date = models.DateField(null=True, blank=True)

    expected_completion_date = models.DateField(null=True, blank=True)

    actual_completion_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.proposal.title


class ProjectUpdate(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="updates"
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    progress = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=Project.Status.choices
    )

    description = models.TextField(
        help_text="Describe the work completed and remaining activities."
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.project} - {self.progress}%"
