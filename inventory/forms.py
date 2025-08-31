from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Checkout

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("email",)

class RequestCheckoutForm(forms.ModelForm):
    due_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        help_text="Please select the date and time you plan to return the equipment."
    )

    class Meta:
        model = Checkout
        fields = ['due_date', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }