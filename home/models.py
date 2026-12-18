
from django.db import models
from django.contrib.auth.models import User


# ==========================================
# Contact Model
# ==========================================

class Contact(models.Model):
    sno = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    content = models.TextField()
    timeStamp = models.DateField(
        auto_now_add=True,
        blank=True
    )

    def __str__(self):
        return f"Message from {self.name}"


# ==========================================
# City Model
# ==========================================

class City(models.Model):
    city = models.CharField(
        max_length=100,
        blank=True
    )

    def __str__(self):
        return self.city or f"City #{self.pk}"


# ==========================================
# Status Model
# ==========================================

class Status(models.Model):
    status = models.CharField(
        max_length=20,
        null=True
    )

    def __str__(self):
        return self.status or "Unknown status"


# ==========================================
# Customer Model
# ==========================================

class Customer(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True
    )

    phone = models.CharField(
        max_length=20,
        null=True
    )

    address = models.CharField(
        max_length=100,
        null=True
    )

    image = models.ImageField(
        upload_to='customer/',
        null=True
    )

    date_joined = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        if self.user:
            return self.user.username

        return f"Customer #{self.pk}"


# ==========================================
# Service Model
# ==========================================

class Service(models.Model):
    service_id = models.AutoField(
        primary_key=True
    )

    service_name = models.CharField(
        max_length=50
    )

    service_desc = models.TextField()

    image = models.FileField(
        null=True
    )

    pub_date = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        return self.service_name


# ==========================================
# Service Provider Model
# ==========================================

class Service_Man(models.Model):
    status = models.ForeignKey(
        Status,
        on_delete=models.CASCADE,
        null=True
    )

    city = models.ForeignKey(
        City,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True
    )

    phone = models.CharField(
        max_length=20,
        null=True
    )

    image = models.ImageField(
        upload_to='service_man/',
        null=True
    )

    cert = models.FileField(
        upload_to='service_man/',
        null=True,
        default='service_man/certificate.png'
    )

    address = models.CharField(
        max_length=100,
        null=True
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    experience = models.IntegerField(
        default=0
    )

    date_joined = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        if self.user:
            return self.user.username

        return f"Service Provider #{self.pk}"


# ==========================================
# Booking Model
# ==========================================

class Booking(models.Model):
    status = models.ForeignKey(
        Status,
        on_delete=models.CASCADE,
        null=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        null=True
    )

    user = models.ForeignKey(
        Service_Man,
        on_delete=models.CASCADE,
        null=True
    )

    book_date = models.DateField(
        null=True
    )

    book_days = models.CharField(
        max_length=100,
        null=True
    )

    book_hours = models.CharField(
        max_length=100,
        null=True
    )

    def __str__(self):
        customer_name = "Unknown customer"
        provider_name = "Unknown provider"

        if self.customer and self.customer.user:
            customer_name = (
                self.customer.user.first_name
                or self.customer.user.username
            )

        if self.user and self.user.user:
            provider_name = (
                self.user.user.first_name
                or self.user.user.username
            )

        return f"{customer_name} books {provider_name}"


# ==========================================
# Booking Update Model
# ==========================================

class BookUpdate(models.Model):
    update_id = models.AutoField(
        primary_key=True
    )

    book_id = models.IntegerField(
        default=""
    )

    update_desc = models.CharField(
        max_length=500
    )

    timestamp = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        if len(self.update_desc) > 30:
            return self.update_desc[:30] + "..."

        return self.update_desc
