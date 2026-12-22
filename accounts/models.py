
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


phone_validator = RegexValidator(
    regex=r'^9[6-8][0-9]{8}$',
    message="Enter a valid 10-digit Nepali phone number."
)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    middle_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(
    max_length=10,
    unique=True,
    blank=True,
    null=True,
    validators=[phone_validator]
)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.user.username



class School(models.Model):
    owner = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='school'
    )

    school_name = models.CharField(max_length=200)

    address = models.TextField()

    phone_number = models.CharField(
        max_length=10,
        validators=[phone_validator]
    )

    email = models.EmailField()

    logo = models.ImageField(
        upload_to='school_logos/',
        blank=True,
        null=True
    )

    academic_year = models.CharField(max_length=20)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.school_name


class ContactMessage(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='contact_messages'
    )

    subject = models.CharField(max_length=200)
    message = models.TextField()

    admin_reply = models.TextField(blank=True)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} - {self.user.username}"
