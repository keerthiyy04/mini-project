from django.db import models
from django.contrib.auth.models import User

# ==========================
# CATEGORY MODEL
# ==========================
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ==========================
# PRODUCT MODEL
# ==========================
class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    # Stock levels
    maximum_stock = models.PositiveIntegerField(default=100)
    minimum_stock = models.PositiveIntegerField(default=20)
    reorder_level = models.PositiveIntegerField(default=60)
    reorder_quantity = models.PositiveIntegerField(default=40)

    # Current stock
    current_stock = models.PositiveIntegerField(default=100)

    # Supplier info
    lead_time_days = models.PositiveIntegerField(default=7)
    last_reorder_date = models.DateField(blank=True, null=True)

    # Add purchase & sale price
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.name

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock



# ==========================
# PURCHASE MODEL
# ==========================
class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    @property
    def total_cost(self):
        return self.quantity * self.purchase_price

    def save(self, *args, **kwargs):
        # When creating a new purchase, increase stock
        if not self.pk:
            self.product.current_stock += self.quantity
            self.product.save()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Purchased {self.product.name} - {self.quantity} units"


# ==========================
# SALE MODEL
# ==========================
class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    sold_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    @property
    def total_sale(self):
        return self.quantity * self.sale_price

    def save(self, *args, **kwargs):
        # When creating a new sale, reduce stock
        if not self.pk:
            if self.product.current_stock < self.quantity:
                raise ValueError("Not enough stock for sale")

            self.product.current_stock -= self.quantity
            self.product.save()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Sale {self.product.name} - {self.quantity} units"







