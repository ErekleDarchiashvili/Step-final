from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.URLField()
    description = models.TextField()
    category = models.CharField(max_length=100)
    subcategory = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)

    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(review.rating for review in reviews) / reviews.count(), 1)
        return 0

    def review_count(self):
        return self.reviews.count()

    def __str__(self):
        return self.name


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    rating = models.IntegerField()
    text = models.TextField()

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.product.name}"


class CartItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"