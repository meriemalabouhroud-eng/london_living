from django import forms
from .models import University, Student, Guarantor, Document, Application, ApplicationChoice, Decision, Booking

class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = ["name", "address", "website"]

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = "__all__"
        widgets = {f: forms.DateInput(attrs={"type": "date"})
                   for f in ["date_of_birth", "study_start_date", "arrival_date"]}
class GuarantorForm(forms.ModelForm):
    class Meta:
        model = Guarantor
        fields = "__all__"
class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["doc_type", "file"]
class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["student", "arrival_date", "end_date", "weekly_budget", "preferences"]
        widgets = {f: forms.DateInput(attrs={"type": "date"}) for f in ["arrival_date", "end_date"]}

    def clean(self):
        data = super().clean()
        start, end = data.get("arrival_date"), data.get("end_date")
        if start and end and end <= start:
            raise forms.ValidationError("End date must be after arrival date.")
        return data

ChoiceFormSet = forms.inlineformset_factory(
    Application, ApplicationChoice, fields=["rank", "room_type", "residence", "borough"],
    min_num=1, validate_min=True, extra=2, can_delete=False)

class DecisionForm(forms.ModelForm):
    class Meta:
        model = Decision
        fields = ["status", "comment"]

    def clean(self):
        data = super().clean()
        if data.get("status") == "refused" and not data.get("comment"):
            raise forms.ValidationError("Give the reason for the refusal.")
        return data
class OfferForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["room", "start_date", "end_date"]
        widgets = {f: forms.DateInput(attrs={"type": "date"}) for f in ["start_date", "end_date"]}