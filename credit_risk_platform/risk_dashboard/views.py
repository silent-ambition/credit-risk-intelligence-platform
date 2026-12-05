from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Sum, Q
from django.db.models.functions import TruncMonth

from .models import Borrower, Loan, PaymentHistory
from .forms import BorrowerForm, LoanForm, PaymentForm


# ---------- Dashboard ----------
@login_required
def dashboard(request):
    total_borrowers = Borrower.objects.count()
    total_loans = Loan.objects.count()
    active_loans = Loan.objects.filter(status__in=["CURRENT", "LATE"]).count()
    total_disbursed = Loan.objects.aggregate(total=Sum("principal_amount"))["total"] or 0

    # Loan status distribution
    status_counts = (
        Loan.objects.values("status").annotate(count=Count("id")).order_by("status")
    )
    status_labels = [item["status"].title() for item in status_counts]
    status_data = [item["count"] for item in status_counts]

    # Top purposes
    purpose_counts = (
        Loan.objects.values("purpose")
        .annotate(count=Count("id"))
        .order_by("-count")[:6]
    )
    purpose_labels = [item["purpose"] for item in purpose_counts]
    purpose_data = [item["count"] for item in purpose_counts]

    # Delinquency rate
    denom = Loan.objects.exclude(status="PAID").count()
    late_loans = Loan.objects.filter(status__in=["LATE", "DEFAULT"]).count()
    delinquency_rate = round((late_loans / denom) * 100, 2) if denom else 0.0

    # Avg rate by credit-score band
    high_risk_avg_rate = (
        Loan.objects.filter(borrower__credit_score__lt=600).aggregate(
            r=Avg("interest_rate")
        )["r"]
        or 0
    )
    low_risk_avg_rate = (
        Loan.objects.filter(borrower__credit_score__gte=750).aggregate(
            r=Avg("interest_rate")
        )["r"]
        or 0
    )

    # Monthly issued loans (last 6 months)
    monthly = (
        Loan.objects.annotate(month=TruncMonth("issue_date"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("month")[:6]
    )
    monthly_labels = [m["month"].strftime("%b %Y") for m in monthly if m["month"]]
    monthly_data = [m["count"] for m in monthly]

    # Top 5 borrowers by total exposure
    top_borrowers = (
        Borrower.objects.annotate(exposure=Sum("loans__principal_amount"))
        .order_by("-exposure")[:5]
    )

    context = {
        "total_borrowers": total_borrowers,
        "total_loans": total_loans,
        "active_loans": active_loans,
        "total_disbursed": total_disbursed,
        "delinquency_rate": delinquency_rate,
        "high_risk_avg_rate": round(float(high_risk_avg_rate), 2),
        "low_risk_avg_rate": round(float(low_risk_avg_rate), 2),
        "status_labels": status_labels,
        "status_data": status_data,
        "purpose_labels": purpose_labels,
        "purpose_data": purpose_data,
        "monthly_labels": monthly_labels,
        "monthly_data": monthly_data,
        "top_borrowers": top_borrowers,
    }
    return render(request, "risk_dashboard/dashboard.html", context)


# ---------- Borrower ----------
@login_required
def borrower_list(request):
    q = request.GET.get("q", "").strip()
    borrowers = Borrower.objects.all()
    if q:
        borrowers = borrowers.filter(
            Q(full_name__icontains=q) | Q(borrower_id__icontains=q)
        )
    return render(
        request,
        "risk_dashboard/borrower_list.html",
        {"borrowers": borrowers, "query": q},
    )


@login_required
def borrower_create(request):
    if request.method == "POST":
        form = BorrowerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Loan borrower created successfully.")
            return redirect("borrower_list")
    else:
        form = BorrowerForm()
    return render(
        request,
        "risk_dashboard/borrower_form.html",
        {"form": form, "title": "Add Borrower"},
    )


# ---------- Loan ----------
@login_required
def loan_list(request):
    q = request.GET.get("q", "").strip()
    loans = Loan.objects.select_related("borrower").all()
    if q:
        loans = loans.filter(
            Q(loan_id__icontains=q) | Q(borrower__full_name__icontains=q)
        )
    return render(
        request, "risk_dashboard/loan_list.html", {"loans": loans, "query": q}
    )


@login_required
def loan_create(request):
    if request.method == "POST":
        form = LoanForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Loan created successfully.")
            return redirect("loan_list")
    else:
        form = LoanForm()
    return render(
        request,
        "risk_dashboard/loan_form.html",
        {"form": form, "title": "Add Loan"},
    )


# ---------- Payment ----------
@login_required
def loan_detail(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    payments = loan.payments.all()
    return render(
        request,
        "risk_dashboard/loan_detail.html",
        {"loan": loan, "payments": payments},
    )


@login_required
def loan_update(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    if request.method == "POST":
        form = LoanForm(request.POST, instance=loan)
        if form.is_valid():
            form.save()
            messages.success(request, "Loan updated successfully.")
            return redirect("loan_detail", pk=loan.pk)
    else:
        form = LoanForm(instance=loan)
    return render(
        request,
        "risk_dashboard/loan_form.html",
        {"form": form, "title": "Update Loan"},
    )


@login_required
def loan_delete(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    if request.method == "POST":
        loan.delete()
        messages.success(request, "Loan deleted successfully.")
        return redirect("loan_list")
    return render(
        request,
        "risk_dashboard/loan_confirm_delete.html",
        {"loan": loan},
    )


# ---------- Payment ----------
@login_required
def payment_list(request):
    q = request.GET.get("q", "").strip()
    payments = PaymentHistory.objects.select_related("loan", "loan__borrower").all()
    if q:
        payments = payments.filter(
            Q(loan__loan_id__icontains=q)
            | Q(loan__borrower__full_name__icontains=q)
        )
    return render(
        request,
        "risk_dashboard/payment_list.html",
        {"payments": payments, "query": q},
    )


@login_required
def payment_detail(request, pk):
    payment = get_object_or_404(PaymentHistory, pk=pk)
    return render(
        request,
        "risk_dashboard/payment_detail.html",
        {"payment": payment},
    )


@login_required
def payment_update(request, pk):
    payment = get_object_or_404(PaymentHistory, pk=pk)
    if request.method == "POST":
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            messages.success(request, "Payment updated successfully.")
            return redirect("payment_detail", pk=payment.pk)
    else:
        form = PaymentForm(instance=payment)
    return render(
        request,
        "risk_dashboard/payment_form.html",
        {"form": form, "title": "Update Payment"},
    )


@login_required
def payment_delete(request, pk):
    payment = get_object_or_404(PaymentHistory, pk=pk)
    if request.method == "POST":
        payment.delete()
        messages.success(request, "Payment deleted successfully.")
        return redirect("payment_list")
    return render(
        request,
        "risk_dashboard/payment_confirm_delete.html",
        {"payment": payment},
    )


@login_required
def payment_create(request, loan_id=None):
    initial = {}
    if loan_id:
        initial["loan"] = loan_id

    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save()

            # Auto-update loan status based on days_late
            loan = payment.loan
            if payment.days_late == 0:
                if loan.status == "LATE":
                    loan.status = "CURRENT"
            elif payment.days_late > 30:
                loan.status = "LATE"
            loan.save()

            messages.success(request, "Payment recorded and loan status updated.")
            return redirect("loan_list")
    else:
        form = PaymentForm(initial=initial)

    return render(
        request,
        "risk_dashboard/payment_form.html",
        {"form": form, "title": "Record Payment"},
    )


# ---------- Report ----------
@login_required
def report(request):
    total_borrowers = Borrower.objects.count()
    total_loans = Loan.objects.count()
    total_disbursed = Loan.objects.aggregate(total=Sum("principal_amount"))["total"] or 0
    total_collected = PaymentHistory.objects.aggregate(
        total=Sum("amount_paid")
    )["total"] or 0

    status_counts = (
        Loan.objects.values("status").annotate(count=Count("id")).order_by("status")
    )
    purpose_counts = (
        Loan.objects.values("purpose")
        .annotate(count=Count("id"), total=Sum("principal_amount"))
        .order_by("-count")
    )

    risk_bands = (
        Borrower.objects.values("credit_score")
        .order_by("credit_score")
    )

    context = {
        "total_borrowers": total_borrowers,
        "total_loans": total_loans,
        "total_disbursed": total_disbursed,
        "total_collected": total_collected,
        "status_counts": status_counts,
        "purpose_counts": purpose_counts,
    }
    return render(request, "risk_dashboard/report.html", context)