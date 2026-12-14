from django import forms
from applications.models import Booking
from .models import Agreement, AgreementVersion, RightToRentCheck, Payment, PaymentAllocation
from .models import DepositTransaction

class AgreementForm(forms.ModelForm):
    class Meta:
        model = Agreement
        fields = ["ID_booking", "occupants"]

    def clean_ID_booking(self):
        booking = self.cleaned_data["ID_booking"]
        if booking.status != "confirmed":
            raise forms.ValidationError("The booking must be confirmed.")
        return booking


class VersionForm(forms.ModelForm):
    class Meta:
        model = AgreementVersion
        exclude = ["ID_agreement", "version_number", "date_sent"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        data = super().clean()
        start = data.get("start_date")
        end = data.get("end_date")
        if start and end and end <= start:
            raise forms.ValidationError("End date must be after start date.")
        return data


class RightToRentForm(forms.ModelForm):
    class Meta:
        model = RightToRentCheck
        exclude = ["ID_agreement"]
        widgets = {"check_date": forms.DateInput(attrs={"type": "date"})}


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["ID_student", "payment_date", "amount", "method", "reference"]
        widgets = {"payment_date": forms.DateInput(attrs={"type": "date"})}

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("The amount must be positive.")
        return amount


class AllocationForm(forms.ModelForm):
    class Meta:
        model = PaymentAllocation
        fields = ["ID_invoice", "amount"]

class DepositForm(forms.ModelForm):
    class Meta:
        model = DepositTransaction
        fields = ["kind", "amount", "date", "reason", "ID_invoice"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}        