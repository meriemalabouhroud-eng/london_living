from django import forms
from .models import Room, Residence, Building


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