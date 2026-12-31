from decimal import Decimal, InvalidOperation
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .models import BudgetCategory, Goal, RecurringExpense, Reminder, Task, Transaction


def _to_decimal(raw, default="0"):
    try:
        return Decimal(str(raw).strip())
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(default)


def _money_summary(user=None):
    categories = list(BudgetCategory.objects.filter(owner_id=(user.id if user is not None and getattr(user, 'is_authenticated', False) else -1)).order_by("name"))
    recurring = list(RecurringExpense.objects.filter(owner_id=(user.id if user is not None and getattr(user, 'is_authenticated', False) else -1)).order_by("next_due", "name"))
    monthly_budget = sum((c.limit for c in categories), Decimal("0"))
    total_spent = sum((c.spent for c in categories), Decimal("0"))
    if monthly_budget > 0:
        remaining_pct = max(0, min(100, int(((monthly_budget - total_spent) / monthly_budget) * 100)))
    else:
        remaining_pct = 100

    total_income = Transaction.objects.filter(kind="Income").aggregate(s=Sum("amount"))["s"] or Decimal("0")
    total_savings = Transaction.objects.filter(kind="Savings").aggregate(s=Sum("amount"))["s"] or Decimal("0")
    savings_rate = int((total_savings / total_income) * 100) if total_income > 0 else 0

    return {
        "budget_categories": categories,
        "recurring_expenses": recurring,
        "monthly_budget": monthly_budget,
        "total_spent": total_spent,
        "budget_remaining": max(Decimal("0"), monthly_budget - total_spent),
        "budget_health_pct": remaining_pct,
        "total_income": total_income,
        "total_savings": total_savings,
        "savings_rate": savings_rate,
    }


def dashboard(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    context = {
        "goals": Goal.objects.filter(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1)).order_by("due_date")[:6],
        "tasks": Task.objects.filter(completed=False).order_by("due_date")[:8],
        "reminders": Reminder.objects.filter(done=False).order_by("due_date")[:6],
        **_money_summary(request.user),
    }
    return render(request, "life/dashboard.html", context)


def goals_view(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if title:
            Goal.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                title=title,
                category=request.POST.get("category", "Personal").strip() or "Personal",
                current_value=_to_decimal(request.POST.get("current_value", "0")),
                target_value=_to_decimal(request.POST.get("target_value", "100"), "100"),
                due_date=request.POST.get("due_date") or None,
            )
        return redirect("goals")
    return render(request, "life/goals.html", {"goals": Goal.objects.filter(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1)).order_by("due_date", "id")})


def tasks_view(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if title:
            Task.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                title=title,
                priority=request.POST.get("priority", "Medium"),
                due_date=request.POST.get("due_date") or None,
            )
        return redirect("tasks")
    return render(
        request,
        "life/tasks.html",
        {
            "open_tasks": Task.objects.filter(completed=False).order_by("due_date", "id"),
            "done_tasks": Task.objects.filter(completed=True).order_by("-id")[:15],
        },
    )


def toggle_task(request, task_id):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    task = get_object_or_404(Task, id=task_id)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    return redirect("tasks")


def planner_view(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if title:
            Reminder.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                title=title,
                category=request.POST.get("category", "Reminder").strip() or "Reminder",
                due_date=request.POST.get("due_date") or None,
                time_slot=request.POST.get("time_slot", "").strip(),
            )
        return redirect("planner")
    return render(
        request,
        "life/planner.html",
        {
            "reminders": Reminder.objects.filter(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1)).order_by("done", "due_date", "id"),
            "recurring_expenses": RecurringExpense.objects.filter(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1)).order_by("next_due"),
        },
    )


def money_view(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "category":
            name = request.POST.get("name", "").strip()
            if name:
                BudgetCategory.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                    name=name,
                    limit=_to_decimal(request.POST.get("limit", "0")),
                    spent=_to_decimal(request.POST.get("spent", "0")),
                )
        elif action == "recurring":
            name = request.POST.get("name", "").strip()
            if name:
                cat_id = request.POST.get("category") or None
                RecurringExpense.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                    name=name,
                    amount=_to_decimal(request.POST.get("amount", "0")),
                    cycle=request.POST.get("cycle", "Monthly"),
                    next_due=request.POST.get("next_due") or None,
                    category_id=cat_id,
                )
        elif action == "transaction":
            title = request.POST.get("title", "").strip()
            amount = _to_decimal(request.POST.get("amount", "0"))
            kind = request.POST.get("kind", "Expense")
            cat_id = request.POST.get("category") or None
            if title and amount > 0:
                tx = Transaction.objects.create(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1), 
                    title=title,
                    kind=kind,
                    amount=amount,
                    category_id=cat_id,
                )
                if kind == "Expense" and tx.category:
                    tx.category.spent += amount
                    tx.category.save(update_fields=["spent"])
        return redirect("money")

    context = {
        **_money_summary(request.user),
        "transactions": Transaction.objects.select_related("category").order_by("-date", "-id")[:25],
    }
    return render(request, "life/money.html", context)


def reports_view(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        from django.shortcuts import redirect as _r
        return _r('/login/?next=' + request.path)
    summary = _money_summary(request.user)
    goals = list(Goal.objects.filter(owner_id=(request.user.id if getattr(request.user, 'is_authenticated', False) else -1)))
    avg_goal_pct = int(sum(g.progress_pct for g in goals) / len(goals)) if goals else 0
    net_cashflow = summary["total_income"] - summary["total_spent"]
    context = {
        **summary,
        "goals": goals,
        "avg_goal_pct": avg_goal_pct,
        "net_cashflow": net_cashflow,
    }
    return render(request, "life/reports.html", context)
