from django import forms
from .models import OtpCode, User, Profile
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import ReadOnlyPasswordHashField, PasswordChangeForm
from phonenumber_field.formfields import PhoneNumberField

class UserCreationForm(forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ('email', 'phone_number', 'username', 'age')
        
    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password1'] and cd['password2'] and cd['password1'] != cd['password2'] :
            raise ValidationError ('passwords dont match .')
        return cd['password2'] 
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        

class UserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(help_text="you cant changing password using <a href=\"../password\"> this form </a>.")
    
    class Meta:
        model = User
        fields = ('email', 'phone_number', 'username', 'age')
        
        
class UserRegistrationForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control','placeholder':'input email....'}))
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'input username....'}))
    phone_number = PhoneNumberField(region='IR', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'input phone....'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'input password....'}))
    age = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'input age....'}))
    def clean_email(self):
        email = self.cleaned_data['email']
        user = User.objects.filter(email=email).exists()
        if user :
            raise ValidationError('this email allrady exists .')
        return email
    

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number']
        user = User.objects.filter(phone_number=phone_number).exists()
        if user:
            raise ValidationError('this phone_number allrady exists .')
        OtpCode.objects.filter(phone_number=phone_number).delete()
        return phone_number
    
class VerifyCodeForm(forms.Form):
    code = forms.IntegerField()


class UserLoginForm(forms.Form):
    phone_number  = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'input phone number....'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'input password....'}))

    
class UserProfileForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'{{user.username}}'}))
    password = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'{{user.password}}'}))



class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['age',]
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))