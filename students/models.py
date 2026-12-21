
from django.db import models
from django.utils import timezone


class SchoolClass(models.Model):
    name = models.CharField(max_length=50)
    section = models.CharField(max_length=10, blank=True)
    academic_year = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name', 'section']
        unique_together = ['name', 'section', 'academic_year']

    def __str__(self):
        return f"{self.name} {self.section} ({self.academic_year})"


class Student(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    admission_number = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    profile_picture = models.ImageField(
        upload_to='student_photos/',
        blank=True,
        null=True
    )

    address = models.TextField()

    class_assigned = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name='students'
    )

    roll_number = models.PositiveIntegerField()

    guardian_name = models.CharField(max_length=150)
    guardian_phone = models.CharField(max_length=10)

    enrolled_date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ['first_name', 'last_name']
        unique_together = ['class_assigned', 'roll_number']

    def save(self, *args, **kwargs):

        if not self.admission_number:
            year = timezone.now().year

            last_student = Student.objects.filter(
                admission_number__startswith=f'STU{year}'
            ).order_by('-admission_number').first()

            if last_student:
                last_number = int(last_student.admission_number[-4:])
                new_number = last_number + 1
            else:
                new_number = 1

            self.admission_number = f'STU{year}{new_number:04d}'

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.admission_number} - {self.first_name} {self.last_name}"
