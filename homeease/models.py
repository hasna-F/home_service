from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


# ============================
# SERVICE MODEL
# ============================
class Service(models.Model):
    DESIGNATION_CHOICES = (
        ('Electrician', 'Electrician'),
        ('Plumber', 'Plumber'),
        ('Carpenter', 'Carpenter'),
        ('Painter', 'Painter'),
        ('AC Technician', 'AC Technician'),
        ('Mechanic', 'Mechanic'),
        ('House Cleaner', 'House Cleaner'),
    )

    name = models.CharField(max_length=50, choices=DESIGNATION_CHOICES, unique=True)
    description = models.TextField()
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


# ============================
# WORKER MODEL (Only One)
# ============================
class Worker(models.Model):
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )

    DESIGNATION_CHOICES = (
        ('Electrician', 'Electrician'),
        ('Plumber', 'Plumber'),
        ('Carpenter', 'Carpenter'),
        ('Painter', 'Painter'),
        ('AC Technician', 'AC Technician'),
        ('Mechanic', 'Mechanic'),
        ('House Cleaner', 'House Cleaner'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE,related_name="worker")
    contact = models.CharField(max_length=20, null=True, blank=True)

    email = models.EmailField(null=True, blank=True)

    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)

    address = models.TextField()
    designation = models.CharField(max_length=50, choices=DESIGNATION_CHOICES, null=True,
    blank=True)

    experience = models.PositiveIntegerField(default=0)
    
    is_approved = models.BooleanField(default=False) 


    photo = models.ImageField(
    upload_to="worker_photos/",
    blank=True,
    null=True,
    default="default-worker.jpg"
)



    def __str__(self):
          return self.user.username


# ============================
# SERVICE REQUEST MODEL
# ============================
class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="customer_requests"
    )
    
    worker = models.ForeignKey(
        Worker,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="worker_requests"
    )

    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    contact = models.CharField(max_length=20, null=True, blank=True)
    description = models.TextField(blank=True, null=True)

    request_date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    customer_address = models.CharField(max_length=255)
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time = models.TimeField(null=True, blank=True)

    completed_at = models.DateTimeField(null=True, blank=True)

    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    feedback = models.TextField(null=True, blank=True)
    is_paid = models.BooleanField(default=False)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    worker_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    worker_paid = models.BooleanField(default=False)
    

    def save(self, *args, **kwargs):
      if self.worker_amount is None and self.service:
        self.worker_amount = Decimal(self.service.price) * Decimal('0.80')
      super().save(*args, **kwargs)



    def __str__(self):
        return f"Request {self.id} - {self.customer.username}"
