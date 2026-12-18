
from django import forms
from .models import Project, ProjectUpdate


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "start_date",
            "expected_completion_date",
        ]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "expected_completion_date": forms.DateInput(attrs={"type": "date"}),
        }


class ProjectUpdateForm(forms.ModelForm):
    class Meta:
        model = ProjectUpdate
        fields = [
            "progress",
            "status",
            "description",
        ]
        widgets = {
            "progress": forms.NumberInput(attrs={
                "min": 0,
                "max": 100,
                "placeholder": "Enter progress percentage"
            }),
            "description": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Describe completed work and remaining activities"
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        progress = cleaned_data.get("progress")
        status = cleaned_data.get("status")

        if status == Project.Status.COMPLETED and progress != 100:
            raise forms.ValidationError(
                "A completed project must have 100% progress."
            )

        return cleaned_data
