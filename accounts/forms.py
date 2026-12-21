
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from .models import Profile, phone_validator, School, ContactMessage
import re


class RegisterForm(forms.ModelForm):

    middle_name = forms.CharField(required=False)

    phone_number = forms.CharField(
        max_length=10,
        validators=[phone_validator]
    )

    profile_picture = forms.ImageField(required=False)

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'username',
            'email',
        ]

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')

        if Profile.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError(
                "This phone number is already registered."
            )

        return phone

    def clean_password(self):
        password = self.cleaned_data.get('password')

        if len(password) < 8 or len(password) > 16:
            raise forms.ValidationError(
                "Password must be between 8 and 16 characters."
            )

        if not re.search(r'[A-Za-z]', password):
            raise forms.ValidationError(
                "Password must contain at least one letter."
            )

        if not re.search(r'[0-9]', password):
            raise forms.ValidationError(
                "Password must contain at least one number."
            )

        if not re.search(r'[^A-Za-z0-9]', password):
            raise forms.ValidationError(
                "Password must contain at least one special symbol."
            )

        return password

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError(
                "Passwords do not match."
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        user.set_password(self.cleaned_data['password'])

        if commit:
            user.save()

            Profile.objects.create(
                user=user,
                middle_name=self.cleaned_data['middle_name'],
                phone_number=self.cleaned_data['phone_number'],
                profile_picture=self.cleaned_data.get('profile_picture')
            )

        return user


class UserUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Enter first name'
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Enter last name'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address'
            }),
        }


class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = [
            'middle_name',
            'phone_number',
            'profile_picture',
        ]

        widgets = {
            'middle_name': forms.TextInput(attrs={
                'placeholder': 'Enter middle name (optional)'
            }),
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter 10-digit phone number'
            }),
        }

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')

        if Profile.objects.filter(
            phone_number=phone
        ).exclude(
            pk=self.instance.pk
        ).exists():
            raise forms.ValidationError(
                "This phone number is already registered."
            )

        return phone


class AccountPasswordChangeForm(PasswordChangeForm):

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')

        if len(password) < 8 or len(password) > 16:
            raise forms.ValidationError(
                "Password must be between 8 and 16 characters."
            )

        if not re.search(r'[A-Za-z]', password):
            raise forms.ValidationError(
                "Password must contain at least one letter."
            )

        if not re.search(r'[0-9]', password):
            raise forms.ValidationError(
                "Password must contain at least one number."
            )

        if not re.search(r'[^A-Za-z0-9]', password):
            raise forms.ValidationError(
                "Password must contain at least one special symbol."
            )

        return password


class SchoolUpdateForm(forms.ModelForm):

    class Meta:
        model = School
        fields = [
            'school_name',
            'address',
            'phone_number',
            'email',
            'logo',
            'academic_year',
        ]

        widgets = {
            'school_name': forms.TextInput(attrs={
                'placeholder': 'Enter school name'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter complete school address',
                'rows': 3
            }),
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter 10-digit phone number'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter official school email'
            }),
            'academic_year': forms.TextInput(attrs={
                'placeholder': 'Example: 2083'
            }),
        }

    def clean_academic_year(self):
        year = self.cleaned_data.get('academic_year', '').strip()

        if not year:
            raise forms.ValidationError(
                "Academic year is required."
            )

        return year


class ContactMessageForm(forms.ModelForm):

    class Meta:
        model = ContactMessage
        fields = ['subject', 'message']

        widgets = {
            'subject': forms.TextInput(attrs={
                'placeholder': 'What do you need help with?'
            }),

            'message': forms.Textarea(attrs={
                'placeholder': 'Describe your problem here...',
                'rows': 6
            }),
        }
