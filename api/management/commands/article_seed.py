from django.core.management.base import BaseCommand
from api.models import Disease, Article


class Command(BaseCommand):
    help = "Seed articles"

    def handle(self, *args, **kwargs):

        articles = [
            {
                "disease": "Eczema",
                "name": "Understanding Eczema",
                "cause": "Genetics, allergens, dry skin, and immune system dysfunction."
            },
            {
                "disease": "Carcinoma",
                "name": "Understanding Carcinoma",
                "cause": "Excessive UV exposure, genetic mutations, and aging."
            },
            {
                "disease": "Rosacea",
                "name": "Understanding Rosacea",
                "cause": "Genetics, abnormal immune response, sun exposure, spicy food, and stress."
            },
            {
                "disease": "Acne",
                "name": "Understanding Acne",
                "cause": "Hormonal changes, excess sebum, clogged pores, and bacterial growth."
            },
            {
                "disease": "Milia",
                "name": "Understanding Milia",
                "cause": "Keratin trapped beneath the skin, skin injury, or newborn development."
            },
            {
                "disease": "Keratosis",
                "name": "Understanding Keratosis",
                "cause": "Sun exposure, aging, or inherited skin conditions depending on the type."
            },
        ]

        for item in articles:
            disease = Disease.objects.get(name=item["disease"])

            Article.objects.get_or_create(
                disease=disease,
                name=item["name"],
                defaults={
                    "cause": item["cause"]
                }
            )

        self.stdout.write(
            self.style.SUCCESS("Article seeding completed.")
        )