from django.contrib import admin
from .models import BudgetCategory, Goal, RecurringExpense, Reminder, Task, Transaction

admin.site.register(Goal)
admin.site.register(Task)
admin.site.register(Reminder)
admin.site.register(BudgetCategory)
admin.site.register(RecurringExpense)
admin.site.register(Transaction)
