# from django import forms
# from django.contrib.auth.models import User
# from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'placeholder': 'Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'password'}))


class PostForm(forms.Form):
    post = forms.CharField(widget=forms.Textarea(attrs={
        'rows': 5,
        'cols': 50,
        'placeholder': 'What\'s on your mind...',
        'class': 'post-input-field',
        }))
    