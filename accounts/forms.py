
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, OrganisationProfile
from challenges.locations import DISTRICT_CHOICES


# --------------------------------------------------
# CITIZEN REGISTRATION
# --------------------------------------------------

SELF_SERVICE_ROLES = [
    ("citizen", "Citizen"),
    ("local_body", "Panchayat / ULB"),
]


class RegisterForm(UserCreationForm):

    district = forms.ChoiceField(choices=[("", "Select district")] + DISTRICT_CHOICES, required=False)
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "email",
            "district",
            "phone",
        )


# --------------------------------------------------
# UNIVERSITY / INDUSTRY / GOVERNMENT REGISTRATION
# --------------------------------------------------

class OrganisationRegistrationForm(forms.ModelForm):

    district = forms.ChoiceField(choices=DISTRICT_CHOICES)
    username = forms.CharField(max_length=150)

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput
    )

    password2 = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput
    )

    registration_number = forms.CharField(
        required=True,
        max_length=100
    )

    class Meta:
        model = OrganisationProfile

        fields = (
            "organisation_name",
            "partner_kind",
            "registration_number",
            "official_email",
            "website",
            "address",
            "district",
            "contact_person",
            "contact_phone",
            "department_name",
            "expertise",
            "verification_document",
        )

        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
            "expertise": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, organisation_type=None, **kwargs):

        self.organisation_type = organisation_type

        super().__init__(*args, **kwargs)

        if organisation_type != OrganisationProfile.OrganisationType.GOVERNMENT:
            self.fields.pop("department_name")
        if organisation_type != OrganisationProfile.OrganisationType.INDUSTRY:
            self.fields.pop("partner_kind")

        if organisation_type == OrganisationProfile.OrganisationType.GOVERNMENT:
            self.fields.pop("expertise")

        self.fields["verification_document"].help_text = (
            "Upload an official registration or recognition document "
            "(PDF, JPG or PNG; maximum 5 MB)."
        )

    def clean_username(self):

        username = self.cleaned_data["username"]

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def clean(self):

        cleaned = super().clean()

        if (
            self.organisation_type
            == OrganisationProfile.OrganisationType.GOVERNMENT
            and not cleaned.get("department_name")
        ):
            self.add_error(
                "department_name",
                "Enter the government department name."
            )

        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error(
                "password2",
                "The passwords do not match."
            )

        return cleaned

    def clean_verification_document(self):

        document = self.cleaned_data.get("verification_document")

        if not document:
            return document

        import os

        allowed_extensions = {
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png",
        }

        extension = os.path.splitext(document.name)[1].lower()

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                "Upload only PDF, JPG or PNG files."
            )

        if document.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "The document must be 5 MB or smaller."
            )

        return document

    def save(self, commit=True):

        profile = super().save(commit=False)

        user = User(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["official_email"],
            role=self.organisation_type,
            phone=self.cleaned_data["contact_phone"],
            district=self.cleaned_data["district"],
            is_active=False,
        )

        user.set_password(self.cleaned_data["password1"])

        if commit:

            user.save()

            profile.user = user
            profile.organisation_type = self.organisation_type

            profile.save()

        return profile


# --------------------------------------------------
# ADMIN ORGANISATION VERIFICATION FORM
# --------------------------------------------------

class OrganisationDecisionForm(forms.Form):

    decision = forms.ChoiceField(
        choices=[
            ("under_review", "Mark under review"),
            ("verified", "Approve and verify"),
            ("rejected", "Reject"),
        ]
    )

    admin_note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3})
    )
