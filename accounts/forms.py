from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, StudentProfile

class StudentRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = CustomUser
        fields = ['username','email','password1','password2']

class TeacherRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = CustomUser
        fields = ['username','email','password1','password2']