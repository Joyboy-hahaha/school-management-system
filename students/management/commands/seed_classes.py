from django.core.management.base import BaseCommand
from students.models import SchoolClass

class Command(BaseCommand):
    def handle(self, *args, **opts):
        year = "2026-2027"  # change to your academic year
        names = ["Nursery", "LKG", "UKG"] + [str(i) for i in range(1, 11)]
        for n in names:
            for s in ["A"]:  # add more sections if needed
                SchoolClass.objects.get_or_create(
                    name=n, section=s, academic_year=year
                )