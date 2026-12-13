from django import forms
from .models import University, Student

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