from django import forms

from properties.models import Residence, Room


def choices_from(queryset, field):
    values = queryset.values_list(field, flat=True).distinct().order_by(field)
    return [("", "All")] + [(v, v) for v in values]


class RoomFilterForm(forms.Form):
    residence = forms.ModelChoiceField(required=False, queryset=Residence.objects.all())
    borough = forms.ChoiceField(required=False)
    room_type = forms.ChoiceField(required=False)
    status = forms.ChoiceField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["borough"].choices = choices_from(Residence.objects, "borough")
        self.fields["room_type"].choices = choices_from(Room.objects, "room_type")
        self.fields["status"].choices = choices_from(Room.objects, "status")