
from django import forms
from django.utils import timezone
from .models import Student, SchoolClass


class CustomImageInput(forms.FileInput):
    pass


class StudentForm(forms.ModelForm):

    class Meta:
        model = Student

        fields = [
            'profile_picture',
            'first_name',
            'last_name',
            'date_of_birth',
            'gender',
            'address',
            'class_assigned',
            'roll_number',
            'guardian_name',
            'guardian_phone',
        ]

        widgets = {
            'profile_picture': CustomImageInput(attrs={
                'accept': 'image/*'
            }),

            'date_of_birth': forms.DateInput(attrs={
                'type': 'date',
                'max': timezone.localdate().isoformat()
            }),

            'class_assigned': forms.Select(),

            'roll_number': forms.NumberInput(attrs={
                'min': 1,
                'placeholder': 'Enter roll number'
            }),

            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': "Enter student's full address"
            }),

            'guardian_phone': forms.TextInput(attrs={
                'placeholder': '98XXXXXXXX',
                'maxlength': '10',
                'minlength': '10',
                'inputmode': 'numeric',
                'pattern': r'9[6-8][0-9]{8}'
            }),
        }

    
    def __init__(self, *args, academic_year=None, **kwargs):
        super().__init__(*args, **kwargs)   

        grade_order = [
            "Nursery", "LKG", "UKG",
            "1", "2", "3", "4", "5",
            "6", "7", "8", "9", "10"
        ]

        classes = SchoolClass.objects.all()
        if academic_year:
            classes = classes.filter(academic_year=academic_year)
        classes = list(classes)

        classes.sort(
            key=lambda obj: (
                grade_order.index(obj.name)
                if obj.name in grade_order else 999,
                obj.section
            )
        )

        self.fields['class_assigned'].choices = [
            ("", "---------")
        ] + [
            (obj.pk, str(obj))
            for obj in classes
    ]


    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        today = timezone.localdate()

        if dob and dob >= today:
            raise forms.ValidationError(
                'Date of birth must be before today.'
            )

        return dob

    def clean_guardian_phone(self):
        phone = self.cleaned_data.get('guardian_phone')

        if not phone.isdigit():
            raise forms.ValidationError(
                'Phone number must contain digits only.'
            )

        if len(phone) != 10:
            raise forms.ValidationError(
                'Nepali phone number must contain exactly 10 digits.'
            )

        if not phone.startswith(('96', '97', '98')):
            raise forms.ValidationError(
                'Enter a valid Nepali mobile number starting with 96, 97 or 98.'
            )

        return phone

    def clean_roll_number(self):
        roll_number = self.cleaned_data.get('roll_number')
        class_assigned = self.cleaned_data.get('class_assigned')

        if roll_number is not None and class_assigned:
            existing_student = Student.objects.filter(
                class_assigned=class_assigned,
                roll_number=roll_number
            )

            if self.instance.pk:
                existing_student = existing_student.exclude(
                    pk=self.instance.pk
                )

            if existing_student.exists():
                raise forms.ValidationError(
                    'This roll number is already assigned in this class. '
                    'Please enter a different roll number.'
                )

        return roll_number
