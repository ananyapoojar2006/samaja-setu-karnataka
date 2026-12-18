
from django import forms
from django.core.exceptions import ValidationError
from .models import Challenge, ChallengeFeedback, FeedbackReply
from .locations import DISTRICT_CHOICES


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(item, initial) for item in data]
        if data:
            return [single_clean(data, initial)]
        return []


class ChallengeForm(forms.ModelForm):
    attachments = MultipleFileField(
        required=False,
        label="Additional photos, videos or documents (up to 5 files)",
    )
    district = forms.ChoiceField(choices=[("", "Select district")] + DISTRICT_CHOICES)
    image = forms.ImageField(
        label="Photo evidence (optional)",
        required=False
    )

    client_lat = forms.FloatField(required=False, widget=forms.HiddenInput())
    client_lon = forms.FloatField(required=False, widget=forms.HiddenInput())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields([
            "title", "description", "district", "locality", "image",
            "attachments", "latitude", "longitude", "client_lat", "client_lon",
        ])

    class Meta:
        model = Challenge
        fields = ["title", "description", "district", "locality", "latitude", "longitude"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "locality": forms.TextInput(attrs={"placeholder": "Village / ward / taluk / hobli"}),
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
        }

    def clean_attachments(self):
        import os
        files = self.cleaned_data.get("attachments", [])
        if len(files) > 5:
            raise ValidationError("Upload no more than 5 additional files.")
        allowed = {
            ".jpg": "image", ".jpeg": "image", ".png": "image",
            ".mp4": "video", ".webm": "video",
            ".pdf": "document", ".doc": "document", ".docx": "document",
        }
        for uploaded in files:
            ext = os.path.splitext(uploaded.name)[1].lower()
            if ext not in allowed:
                raise ValidationError("Allowed files: JPG, PNG, MP4, WEBM, PDF, DOC and DOCX.")
            if uploaded.size > 20 * 1024 * 1024:
                raise ValidationError("Each additional file must be 20 MB or smaller.")
        return files

    def clean_image(self):
        image = self.cleaned_data.get("image")

        if not image:
            return None

        if image.size > 5 * 1024 * 1024:
            raise ValidationError("The photo must be 5 MB or smaller.")

        image_format = getattr(
            getattr(image, "image", None), "format", None
        )

        if image_format not in ("JPEG", "PNG"):
            raise ValidationError(
                "Only JPEG or PNG photos are accepted."
            )

        return image


class ChallengeFeedbackForm(forms.ModelForm):
    class Meta:
        model = ChallengeFeedback
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Share your suggestion or possible solution..."
            })
        }
        labels = {
            "message": "Your feedback"
        }

class FeedbackReplyForm(forms.ModelForm):
    class Meta:
        model = FeedbackReply
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(attrs={
                "rows": 2,
                "placeholder": "Write your reply..."
            })
        }
        labels = {
            "message": "Your reply"
        }
