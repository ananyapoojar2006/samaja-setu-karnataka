from django.conf import settings
from django.db import models
CATEGORIES = [
    ("education", "Education"), ("water", "Water resources"),
    ("sanitation", "Sanitation and waste management"), ("energy", "Energy"),
    ("health", "Healthcare"), ("agriculture", "Agriculture"),
    ("environment", "Environment"), ("urban_development", "Urban infrastructure"),
    ("accessibility", "Accessibility and inclusion"),
    ("public_administration", "Public service delivery"),
    ("livelihood", "Rural livelihoods"), ("other", "Other"),
]
STATUSES = [
    ("submitted", "Submitted"), ("review", "Under review"), ("routed", "Routed"),
    ("in_progress", "In progress"), ("pilot", "Pilot"),
    ("implemented", "Implemented"), ("rejected", "Rejected"),
]
class Challenge(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORIES, blank=True)
    district = models.CharField(max_length=80)
    locality = models.CharField(max_length=120, blank=True, help_text="Village, ward, taluk, hobli or locality")
    latitude = models.FloatField()
    longitude = models.FloatField()
    priority_score = models.FloatField(default=0)
    status = models.CharField(max_length=20, choices=STATUSES, default="submitted")
    duplicate_of = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="duplicates")
    assigned_university = models.ForeignKey(
        "universities.University", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="challenges")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="challenges")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-priority_score", "-created_at"]
    def __str__(self):
        return f"#{self.pk} {self.title}"
class Evidence(models.Model):
    VERDICTS = [("verified", "Verified"), ("review", "Needs review"), ("suspicious", "Suspicious")]
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name="evidence")
    image = models.ImageField(upload_to="evidence/%Y/%m/")
    sha256 = models.CharField(max_length=64, blank=True, default="", db_index=True)
    phash = models.CharField(max_length=16, blank=True, default="")
    client_lat = models.FloatField(null=True, blank=True)     # browser GPS at upload time
    client_lon = models.FloatField(null=True, blank=True)
    trust_score = models.IntegerField(default=0)
    verdict = models.CharField(max_length=12, choices=VERDICTS, default="review")
    reasons = models.JSONField(default=list, blank=True)
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
            related_name="+")
    moderated_at = models.DateTimeField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Evidence for #{self.challenge_id} ({self.verdict}, {self.trust_score})"
class ChallengeVote(models.Model):
    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name="votes"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_votes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["challenge", "user"],
                name="unique_challenge_vote"
            )
        ]

    def __str__(self):
        return f"{self.user} voted for {self.challenge}"


class ChallengeFeedback(models.Model):
    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name="feedback"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_feedback"
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Feedback by {self.user} on {self.challenge}"


class FeedbackReply(models.Model):
    feedback = models.ForeignKey(
        ChallengeFeedback,
        on_delete=models.CASCADE,
        related_name="replies"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_replies"
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Reply by {self.user} on feedback #{self.feedback.pk}"


class ChallengeAttachment(models.Model):
    FILE_TYPES = [
        ("image", "Image"), ("video", "Video"), ("document", "Document"),
    ]
    challenge = models.ForeignKey(
        Challenge, on_delete=models.CASCADE, related_name="attachments"
    )
    file = models.FileField(upload_to="challenge_attachments/%Y/%m/")
    file_type = models.CharField(max_length=12, choices=FILE_TYPES, default="document")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="challenge_attachments"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]

    def __str__(self):
        return f"Attachment for challenge #{self.challenge_id}"
