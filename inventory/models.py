
from django.db import models

# Category model (for product groups like Snacks, Drinks, etc.)
class Category(models.Model):
    name = models.CharField(max_length=100)  # example: "Snacks"
    description = models.TextField(blank=True, null=True)  # optional

    def _str_(self):
        return self.name


# Product model (for actual items)
class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)  # link to Category
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)  # how many items in stock

    def __str__(self):
        return self.name