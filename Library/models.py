from datetime import datetime, time
from math import ceil

from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    isbn = models.CharField(max_length=20, unique=True)
    quantity = models.PositiveIntegerField(default=1)
    available = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


class Member(models.Model):
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=10)
    address = models.TextField()
    membership_id = models.CharField(max_length=8, unique=True, blank=True)
    date_joined = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.membership_id} {self.first_name}"

    def save(self, *args, **kwargs):
        if not self.membership_id:
            last_member = Member.objects.order_by('id').last()
            if last_member and last_member.membership_id:
                try:
                    last_id = int(last_member.membership_id[2:])
                except ValueError:
                    last_id = 0
                new_id = last_id + 1
            else:
                new_id = 1
            self.membership_id = f"SL{new_id:04d}"
        super().save(*args, **kwargs)


class Loan(models.Model):
    STATUS_CHOICES = [
        ("requested", "Requested"),
        ("approved", "Approved"),
        ("returned", "Returned"),
        ("rejected", "Rejected"),
        ("overdue", "Overdue"),
        ("lost", "Lost"),
    ]
    
    book = models.ForeignKey("Book", on_delete=models.CASCADE)
    member = models.ForeignKey("Member", on_delete=models.CASCADE)
    request_date = models.DateField(auto_now_add=True)
    borrow_date = models.DateField(default=timezone.now)
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="requested")
    due_date = models.DateField(null=True, blank=True)
    due_time = models.TimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.member} borrowed {self.book}"

    LATE_FEE_PER_DAY = 50.00

    def due_at(self):
        """Return the exact due moment when a due date has been supplied."""
        if not self.due_date:
            return None
        due_at = datetime.combine(self.due_date, self.due_time or time.max)
        return timezone.make_aware(due_at, timezone.get_current_timezone())

    def days_late(self):
        due_at = self.due_at()
        if not due_at:
            return 0

        # A return date may be entered as the planned return date. Only use it
        # as the actual end of the loan once staff mark the loan as returned.
        if self.status == "returned" and self.return_date:
            end_at = timezone.make_aware(
                datetime.combine(self.return_date, time.max),
                timezone.get_current_timezone(),
            )
        else:
            end_at = timezone.now()

        if end_at > due_at:
            # Charge the first daily fee as soon as the precise due time passes.
            # Each further 24-hour period adds another daily fee.
            return ceil((end_at - due_at).total_seconds() / 86400)
        return 0

    def late_fee(self):
        return round(self.days_late() * self.LATE_FEE_PER_DAY, 2)

    def is_overdue(self):
        return self.days_late() > 0
