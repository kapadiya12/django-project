from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.validators import MinValueValidator, MaxValueValidator


# ================= PROFILE =================

class Profile(models.Model):

    ROLE_CHOICES = [
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    phone = models.CharField(max_length=10)

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='buyer'
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):

    if created:
        Profile.objects.create(user=instance)


# ================= PROPERTY =================

class Property(models.Model):

    PROPERTY_TYPE = [
        ('Apartment', 'Apartment'),
        ('Villa', 'Villa'),
        ('Plot', 'Plot'),
        ('Commercial', 'Commercial'),
    ]

    STATUS = [
        ('Sale', 'For Sale'),
        ('Rent', 'For Rent'),
    ]


    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    
    city = models.CharField(max_length=100)

    area = models.CharField(max_length=150)

    property_type = models.CharField(
        max_length=20,
        choices=PROPERTY_TYPE
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(1000000000)  # 1 Billion
        ]
    )

    bedrooms = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(1000)
        ]
    )

    bathrooms = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(1000)
        ]
    )


    image = models.ImageField(
        upload_to='properties/'
    )

    approved = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title


# ================= INQUIRY =================

class Inquiry(models.Model):

    STATUS_CHOICES = [
        ('new', 'New'),
        ('read', 'Read'),
        ('replied', 'Replied'),
    ]

    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_inquiries'
    )

    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_inquiries'
    )

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE
    )

    # Metadata Fields
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)

    message = models.TextField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='new'
    )

    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.name} → {self.property.title}"


