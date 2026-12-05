from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse


class Borrower(models.Model):
    borrower_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    credit_score = models.IntegerField(
        validators=[MinValueValidator(300), MaxValueValidator(850)]
    )
    annual_income = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    employment_length = models.IntegerField(
        help_text="Years employed", validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.borrower_id})"

    def get_absolute_url(self):
        return reverse("borrower_list")

    @property
    def risk_band(self):
        if self.credit_score >= 750:
            return "Low"
        if self.credit_score >= 650:
            return "Medium"
        if self.credit_score >= 550:
            return "High"
        return "Very High"


class Loan(models.Model):
    LOAN_STATUS = [
        ("CURRENT", "Current"),
        ("LATE", "Late"),
        ("DEFAULT", "Default"),
        ("PAID", "Paid Off"),
    ]
    PURPOSE_CHOICES = [
        ("Debt Consolidation", "Debt Consolidation"),
        ("Home Improvement", "Home Improvement"),
        ("Business", "Business"),
        ("Personal", "Personal"),
        ("Auto", "Auto"),
        ("Education", "Education"),
        ("Other", "Other"),
    ]

    loan_id = models.CharField(max_length=20, unique=True)
    borrower = models.ForeignKey(
        Borrower, on_delete=models.CASCADE, related_name="loans"
    )
    principal_amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(1)]
    )
    interest_rate = models.DecimalField(
        max_digits=5, decimal_places=2, validators=[MinValueValidator(0)]
    )
    term_months = models.IntegerField(validators=[MinValueValidator(1)])
    issue_date = models.DateField()
    status = models.CharField(max_length=10, choices=LOAN_STATUS, default="CURRENT")
    purpose = models.CharField(
        max_length=50, choices=PURPOSE_CHOICES, default="Personal"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.loan_id} — {self.borrower.full_name}"

    def get_absolute_url(self):
        return reverse("loan_list")

    @property
    def monthly_payment(self):
        # Simple amortization approximation
        if self.term_months:
            return round(float(self.principal_amount) / self.term_months, 2)
        return 0.0


class PaymentHistory(models.Model):
    loan = models.ForeignKey(
        Loan, on_delete=models.CASCADE, related_name="payments"
    )
    payment_date = models.DateField()
    amount_paid = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    days_late = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-payment_date"]

    def __str__(self):
        return f"{self.loan.loan_id} — {self.payment_date} (${self.amount_paid})"