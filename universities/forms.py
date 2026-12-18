from django import forms
from .models import Proposal, Team
class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "mentor", "members"]
        widgets = {"members": forms.Textarea(attrs={"rows": 4})}
class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = ["title", "research_status", "existing_solution_notes", "approach", "timeline", "budget"]
        widgets = {"approach": forms.Textarea(attrs={"rows": 6}), "existing_solution_notes": forms.Textarea(attrs={"rows": 4})}
        labels = {"research_status": "Existing solution / research check", "existing_solution_notes": "Existing solutions reviewed and gaps identified", "approach": "Proposed solution and implementation approach"}