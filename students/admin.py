
from django.contrib import admin
from .models import Student, SchoolClass


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'section', 'academic_year')
    list_filter = ('academic_year', 'name')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'admission_number',
        'first_name',
        'last_name',
        'class_assigned',
        'roll_number',
        'guardian_phone',
    )

    search_fields = (
        'admission_number',
        'first_name',
        'last_name',
        'guardian_name',
    )

    list_filter = ('class_assigned', 'gender')
    readonly_fields = ('admission_number',)
