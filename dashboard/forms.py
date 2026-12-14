from django import forms

from properties.models import Residence, Room
from applications.models import Application, ApplicationChoice

def choices_from(queryset, field):
    values = queryset.values_list(field, flat=True).distinct().order_by(field)
    return [("", "All")] + [(v, v) for v in values]


class RoomFilterForm(forms.Form):
    residence = forms.ModelChoiceField(required=False, queryset=Residence.objects.all())
    borough = forms.ChoiceField(required=False)
    room_type = forms.ChoiceField(required=False)
    status = forms.ChoiceField(required=False)
    year = forms.IntegerField(required=False, min_value=2000, max_value=2100)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["borough"].choices = choices_from(Residence.objects, "borough")
        self.fields["room_type"].choices = choices_from(Room.objects, "room_type")
        self.fields["status"].choices = choices_from(Room.objects, "status")
class ApplicationFilterForm(forms.Form):
    status = forms.ChoiceField(required=False, choices=[("", "All")] + Application.STATUS_CHOICES)
    borough = forms.ChoiceField(required=False)
    residence = forms.ModelChoiceField(required=False, queryset=Residence.objects.all())
    room_type = forms.ChoiceField(required=False)
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["borough"].choices = choices_from(Residence.objects, "borough")
        self.fields["room_type"].choices = choices_from(ApplicationChoice.objects, "room_type")        