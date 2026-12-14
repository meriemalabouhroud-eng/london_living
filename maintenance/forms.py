from django import forms
from .models import Complaint, MaintenanceRequest, WorkOrder
from django.contrib.auth.models import User
from properties.models import Residence, Room
class MaintenanceRequestForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ["room", "facility", "category", "urgency", "description", "photo"]
        labels = {"facility": "Or common space"}
class WorkOrderForm(forms.ModelForm):
    block_room = forms.BooleanField(required=False, label="Room cannot be used during the repair")
    class Meta:
        model = WorkOrder
        fields = ["technician", "contractor", "scheduled_for", "diagnosis", "actions", "duration_minutes"]
        widgets = {"scheduled_for": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["technician"].queryset = User.objects.filter(groups__name="Maintenance")

    def clean(self):
        data = super().clean()
        if not data.get("technician") and not data.get("contractor"):
            raise forms.ValidationError("Choose a technician or a contractor.")
        return data    
class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ["subject", "message"]


class ComplaintAnswerForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ["answer", "is_closed"] 
class RequestFilterForm(forms.Form):
    status = forms.ChoiceField(required=False, choices=[("", "All")] + MaintenanceRequest.Status.choices)
    urgency = forms.ChoiceField(required=False, choices=[("", "All")] + MaintenanceRequest.Urgency.choices)
    category = forms.ChoiceField(required=False, choices=[("", "All")] + MaintenanceRequest.Category.choices)
    residence = forms.ModelChoiceField(required=False, queryset=Residence.objects.all())
    technician = forms.ModelChoiceField(required=False, queryset=User.objects.filter(groups__name="Maintenance"))
    room = forms.ModelChoiceField(required=False, queryset=Room.objects.all())
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    fields = ["room", "category", "urgency", "description", "photo"]


class ConfirmForm(forms.Form):
    rating = forms.IntegerField(min_value=1, max_value=5)
    feedback = forms.CharField(required=False, widget=forms.Textarea)               