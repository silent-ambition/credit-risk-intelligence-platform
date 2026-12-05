from django.contrib import admin
from .models import Borrower, Loan, PaymentHistory


@admin.register(Borrower)
class BorrowerAdmin(admin.ModelAdmin):
    list_display = ("borrower_id", "full_name", "credit_score", "annual_income", "risk_band")
    search_fields = ("borrower_id", "full_name", "email")
    list_filter = ("credit_score",)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("loan_id", "borrower", "principal_amount", "interest_rate", "status", "purpose")
    list_filter = ("status", "purpose")
    search_fields = ("loan_id", "borrower__full_name")


@admin.register(PaymentHistory)
class PaymentHistoryAdmin(admin.ModelAdmin):
    list_display = ("loan", "payment_date", "amount_paid", "days_late")
    list_filter = ("days_late",)