from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('Necklaces', 'Necklaces'),
        ('Rings', 'Rings'),
        ('Bracelets', 'Bracelets'),
        ('Earrings', 'Earrings'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(default="Default description")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='Necklaces')
    image = models.ImageField(upload_to='products/')
    image2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image3 = models.ImageField(upload_to='products/', blank=True, null=True)

    def __str__(self):
        return self.name

    # Helper method to get slug version of category for URLs
    def category_slug(self):
        return slugify(self.category)


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    size = models.CharField(max_length=50, blank=True, null=True)  # <-- NEW

    def __str__(self):
        return f"{self.quantity} x {self.product.name} ({self.size}) for {self.user.username}"

    def total_price(self):
        return self.product.price * self.quantity
