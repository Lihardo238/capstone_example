from django.core.management.base import BaseCommand
from api.models import Disease


class Command(BaseCommand):
    help = "Seed initial data"

    def handle(self, *args, **kwargs):
        diseases = [
            'Eczema', 
            'Carcinoma', 
            'Rosacea', 
            'Acne', 
            'Milia', 
            'Keratosis'
        ]

        for disease in diseases:
            Disease.objects.get_or_create(
                name=disease
            )

        self.stdout.write(
            self.style.SUCCESS("Database seeded successfully.")
        )