from django.conf import settings
from django.db import models


class Goal(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=140)
    category = models.CharField(max_length=60, default="Personal")
    current_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    target_value = models.DecimalField(max_digits=12, decimal_places=2, default=100)
    due_date = models.DateField(null=True, blank=True)

    @property
    def progress_pct(self):
        if self.target_value <= 0:
            return 0
        return min(100, int((self.current_value / self.target_value) * 100))

    def __str__(self):
        return self.title


class Task(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    PRIORITY_CHOICES = [
        ("High", "High"),
        ("Medium", "Medium"),
        ("Low", "Low"),
    ]
    title = models.CharField(max_length=160)
    priority = models.CharField(max_length=12, choices=PRIORITY_CHOICES, default="Medium")
    due_date = models.DateField(null=True, blank=True)
    completed = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Reminder(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=60, default="Reminder")
    due_date = models.DateField(null=True, blank=True)
    time_slot = models.CharField(max_length=40, blank=True, default="")
    done = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class BudgetCategory(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=80)
    limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    @property
    def used_pct(self):
        if self.limit <= 0:
            return 0
        return min(100, int((self.spent / self.limit) * 100))

    @property
    def remaining(self):
        return max(0, self.limit - self.spent)

    def __str__(self):
        return self.name


class RecurringExpense(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    CYCLE_CHOICES = [
        ("Weekly", "Weekly"),
        ("Monthly", "Monthly"),
        ("Quarterly", "Quarterly"),
        ("Yearly", "Yearly"),
    ]
    name = models.CharField(max_length=120)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    cycle = models.CharField(max_length=20, choices=CYCLE_CHOICES, default="Monthly")
    next_due = models.DateField(null=True, blank=True)
    category = models.ForeignKey(
        BudgetCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="recurring_items"
    )

    def __str__(self):
        return f"{self.name} ({self.cycle})"


class Transaction(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    KIND_CHOICES = [
        ("Income", "Income"),
        ("Expense", "Expense"),
        ("Savings", "Savings"),
    ]
    title = models.CharField(max_length=140)
    kind = models.CharField(max_length=12, choices=KIND_CHOICES, default="Expense")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    category = models.ForeignKey(
        BudgetCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions"
    )

    def __str__(self):
        return f"{self.kind}: {self.title} ({self.amount})"
