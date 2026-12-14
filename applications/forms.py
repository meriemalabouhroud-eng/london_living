from django import forms
from .models import University, Student, Guarantor, Document, Application, ApplicationChoice, Decision, Booking
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group

class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = ["name", "address", "website"]

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        exclude = ["user"]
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
class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if (User.objects.filter(username__iexact=email).exists()
                or Student.objects.filter(email__iexact=email).exists()):
            raise forms.ValidationError("This email is already registered. Please contact reception.")
        return email

    def save(self):
        data = self.cleaned_data
        user = super().save(commit=False)
        user.username = data["email"]
        user.save()
        user.groups.add(Group.objects.get_or_create(name="Student")[0])
        Student.objects.create(user=user, first_name=data["first_name"], last_name=data["last_name"],
                               email=data["email"], date_of_birth=data["date_of_birth"])
        return user

class MyProfileForm(StudentForm):
    class Meta(StudentForm.Meta):
        exclude = ["user", "email"]

class MyApplicationForm(ApplicationForm):
    class Meta(ApplicationForm.Meta):
        fields = ["arrival_date", "end_date", "weekly_budget", "preferences"]
class MyGuarantorForm(forms.ModelForm):
    class Meta:
        model = Guarantor
        fields = ["name", "relationship", "address", "phone", "email", "document"]