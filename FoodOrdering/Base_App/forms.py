from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CheckoutForm(forms.Form):
    name = forms.CharField(max_length=120)
    email = forms.EmailField(required=False)
    address = forms.CharField(widget=forms.Textarea, max_length=500)

class FeedbackForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea, max_length=1000)
    rating = forms.IntegerField(min_value=1, max_value=5, initial=5)

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email")
