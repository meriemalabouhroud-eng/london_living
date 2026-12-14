from django import forms
from .models import (Room, Residence, Building, AccommodationType,
                     Pricing, SharedFacility, UnavailablePeriod, Inspection)


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = "__all__"


class ResidenceForm(forms.ModelForm):
    class Meta:
        model = Residence
        fields = "__all__"


class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = "__all__"


class AccommodationTypeForm(forms.ModelForm):
    class Meta:
        model = AccommodationType
        fields = "__all__"


class PricingForm(forms.ModelForm):
    class Meta:
        model = Pricing
        fields = "__all__"
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class SharedFacilityForm(forms.ModelForm):
    class Meta:
        model = SharedFacility
        fields = "__all__"


class UnavailablePeriodForm(forms.ModelForm):
    class Meta:
        model = UnavailablePeriod
        fields = "__all__"
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class InspectionForm(forms.ModelForm):
    class Meta:
        model = Inspection
        exclude = ["inspector"]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }