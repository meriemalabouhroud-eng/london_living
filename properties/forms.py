from django import forms
from .models import Room, Residence

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = "__all__"

class ResidenceForm(forms.ModelForm):
    class Meta:
        model = Residence
        fields = "__all__"