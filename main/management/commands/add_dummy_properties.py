import random
import os

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files import File

from main.models import Property


class Command(BaseCommand):

    help = "Create 50 properties using 5 images"


    def handle(self, *args, **kwargs):

        seller = User.objects.filter(profile__role='seller').first()

        if not seller:
            self.stdout.write("❌ Create one seller first")
            return


        image_dir = "media/sample_images/"

        if not os.path.exists(image_dir):
            self.stdout.write("❌ Create media/sample_images/ folder")
            return


        images = os.listdir(image_dir)

        if len(images) < 5:
            self.stdout.write("❌ Add at least 5 images")
            return


        cities = ["Delhi", "Mumbai", "Pune", "Jaipur", "Surat"]
        areas = ["Sector 1", "MG Road", "Central Park", "Ring Road"]

        types = ["Apartment", "Villa", "Plot", "Commercial"]


        for i in range(50):

            img_name = random.choice(images)

            img_path = os.path.join(image_dir, img_name)


            prop = Property.objects.create(

                owner=seller,

                title=f"Sample Property {i+1}",

                description="Test property for filter and search.",

                price=random.randint(2000000, 15000000),

                city=random.choice(cities),

                area=random.choice(areas),

                property_type=random.choice(types),

                status="Sale",

                bedrooms=random.randint(1, 5),

                bathrooms=random.randint(1, 4),

                approved=True,
            )


            with open(img_path, "rb") as img:

                prop.image.save(
                    f"property_{i+1}.jpg",
                    File(img),
                    save=True
                )


        self.stdout.write("🔥 50 Properties Created Using 5 Images!")
