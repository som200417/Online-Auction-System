from django import forms
from django.contrib.auth.models import User
from .models import *
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate
from django.contrib import messages
class CustomAuthForm(AuthenticationForm):
    """Handles uname/pwd → username/password mapping"""
    
    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': ' '
            # Remove 'name': 'uname' - Django auto-assigns 'username'
        })
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': ' '
            # Remove 'name': 'pwd' - Django auto-assigns 'password'
        })
    )
    
    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        
        if username and password:
            self.user_cache = authenticate(
                self.request,
                username=username,
                password=password
            )
            if self.user_cache is None:
                raise forms.ValidationError(
                    self.error_messages['invalid_login'],
                    code='invalid_login',
                )
            else:
                self.confirm_login_allowed(self.user_cache)
        return self.cleaned_data

class AddProductForm(forms.Form):
    p_name = forms.CharField(
        label="Product Name", 
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    price = forms.DecimalField(
        label="Starting Price", 
        min_value=0, 
        decimal_places=2, 
        max_digits=10,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    
    cat = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        label="Category",
        empty_label="Select Category",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    scat = forms.ModelChoiceField(
        queryset=Sub_Category.objects.all(),  # ✅ FULL queryset (not empty)
        label="Sub Category",
        empty_label="Select Sub-Category",
        required=True,  # ✅ Required
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date = forms.ModelChoiceField(
        queryset=Session_date.objects.all(),
        label="Auction Date",
        empty_label="Select Date",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    time = forms.ModelChoiceField(
        queryset=Session_Time.objects.all(),  # ✅ FULL queryset (not empty)
        label="Auction Time",
        empty_label="Select Time",
        required=True,  # ✅ Required
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    image = forms.ImageField(
        label="Product Image",
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'})
    )