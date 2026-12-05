from django import forms
from django.utils import timezone
from .models import Borrower, Loan, PaymentHistory


class BorrowerForm(forms.ModelForm):
    class Meta:
        model = Borrower
        fields = [
            "borrower_id",
            "full_name",
            "email",
            "credit_score",
            "annual_income",
            "employment_length",
        ]
        widgets = {
            "borrower_id": forms.TextInput(attrs={"placeholder": "e.g., BR-0001"}),
            "full_name": forms.TextInput(attrs={"placeholder": "John Doe"}),
            "email": forms.EmailInput(attrs={"placeholder": "john@example.com"}),
            "credit_score": forms.NumberInput(attrs={"min": 300, "max": 850}),
            "annual_income": forms.NumberInput(attrs={"step": "0.01"}),
            "employment_length": forms.NumberInput(attrs={"min": 0}),
        }

    def clean_credit_score(self):
        score = self.cleaned_data["credit_score"]
        if not (300 <= score <= 850):
            raise forms.ValidationError("Credit score must be between 300 and 850.")
        return score


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = [
            "loan_id",
            "borrower",
            "principal_amount",
            "interest_rate",
            "term_months",
            "issue_date",
            "status",
            "purpose",
        ]
        widgets = {
            "loan_id": forms.TextInput(attrs={"placeholder": "e.g., LN-0001"}),
            "principal_amount": forms.NumberInput(attrs={"step": "0.01"}),
            "interest_rate": forms.NumberInput(attrs={"step": "0.01"}),
            "term_months": forms.NumberInput(attrs={"min": 1}),
            "issue_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_interest_rate(self):
        rate = self.cleaned_data["interest_rate"]
        if rate < 0 or rate > 100:
            raise forms.ValidationError("Interest rate must be between 0 and 100.")
        return rate

    def clean_issue_date(self):
        d = self.cleaned_data["issue_date"]
        if d > timezone.now().date():
            raise forms.ValidationError("Issue date cannot be in the future.")
        return d


class PaymentForm(forms.ModelForm):
    class Meta:
        model = PaymentHistory
        fields = ["loan", "payment_date", "amount_paid", "days_late", "notes"]
        widgets = {
            "payment_date": forms.DateInput(attrs={"type": "date"}),
            "amount_paid": forms.NumberInput(attrs={"step": "0.01"}),
            "days_late": forms.NumberInput(attrs={"min": 0}),
            "notes": forms.TextInput(attrs={"placeholder": "Optional notes"}),
        }

    def clean_payment_date(self):
        d = self.cleaned_data["payment_date"]
        if d > timezone.now().date():
            raise forms.ValidationError("Payment date cannot be in the future.")
        return d