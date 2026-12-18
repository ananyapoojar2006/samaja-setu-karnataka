
from django.conf import settings
from django.db import models


class University(models.Model):

    class InvitationStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    name = models.CharField(max_length=200)
    district = models.CharField(max_length=80)
    expertise = models.TextField(
        help_text="Keywords describing what this university can solve, e.g. water treatment, "
                  "borewell recharge, solar energy, rural health, agriculture"
    )
    contact_email = models.EmailField(blank=True)

    coordinator = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="university",
        limit_choices_to={"role": "university"}
    )

    invitation_status = models.CharField(
        max_length=10,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING
    )

    invited_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "universities"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Team(models.Model):
    challenge = models.ForeignKey(
        "challenges.Challenge",
        on_delete=models.CASCADE,
        related_name="teams"
    )
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="teams"
    )
    name = models.CharField(max_length=120)
    mentor = models.CharField(max_length=120, help_text="Faculty mentor")
    members = models.TextField(help_text="One student per line, with branch")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.university})"


class Proposal(models.Model):
    STATUS = [
        ("submitted", "Submitted"),
        ("approved", "Approved"),
        ("returned", "Returned")
    ]

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="proposals"
    )
    title = models.CharField(max_length=200)
    approach = models.TextField()
    timeline = models.CharField(max_length=200, help_text="e.g. 8 weeks")
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    RESEARCH_CHOICES = [
        ("existing", "Existing solution identified"),
        ("adaptation", "Existing solution needs adaptation"),
        ("new", "No suitable existing solution — develop a new one"),
    ]

    research_status = models.CharField(
        max_length=16,
        choices=RESEARCH_CHOICES,
        default="new"
    )
    existing_solution_notes = models.TextField(
        blank=True,
        help_text="Mention prior research, products, patents or solutions reviewed "
                  "and what gaps remain."
    )
    status = models.CharField(
        max_length=12,
        choices=STATUS,
        default="submitted"
    )
    comment = models.TextField(blank=True)
    gov_status = models.CharField(
        max_length=12,
        default="pending",
        choices=[
            ("pending", "Awaiting decision"),
            ("sanctioned", "Sanctioned"),
            ("declined", "Declined")
        ]
    )
    gov_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class RoomMessage(models.Model):
    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name="messages"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class ProjectTimeline(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        DELAYED = "delayed", "Delayed"
        COMPLETED = "completed", "Completed"

    proposal = models.OneToOneField(
        Proposal,
        on_delete=models.CASCADE,
        related_name="project_timeline"
    )
    start_date = models.DateField()
    expected_completion_date = models.DateField()
    progress_percent = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    delay_reason = models.TextField(blank=True)
    actual_completion_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Timeline: {self.proposal.title}"


class ProjectUpdate(models.Model):

    timeline = models.ForeignKey(
        ProjectTimeline,
        on_delete=models.CASCADE,
        related_name="updates"
    )
    progress_percent = models.PositiveSmallIntegerField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Update: {self.timeline.proposal.title}"
