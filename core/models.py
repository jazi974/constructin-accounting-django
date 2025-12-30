from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal


# -----------------------------
# COMPANY
# -----------------------------
class Company(models.Model):
    name = models.CharField(max_length=255)
    vat_number = models.CharField(max_length=50, blank=True, null=True)
    currency = models.CharField(max_length=10, default="OMR")
    financial_year_start = models.DateField()
    financial_year_end = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -----------------------------
# PROJECT (CONSTRUCTION CORE)
# -----------------------------
class Project(models.Model):
    STATUS_CHOICES = [
        ("Ongoing", "Ongoing"),
        ("Completed", "Completed"),
        ("On Hold", "On Hold"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    client_name = models.CharField(max_length=255)
    contract_value = models.DecimalField(max_digits=14, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Ongoing")

    def __str__(self):
        return self.name


# -----------------------------
# CHART OF ACCOUNTS
# -----------------------------
class Account(models.Model):
    ACCOUNT_TYPES = [
        ("Asset", "Asset"),
        ("Liability", "Liability"),
        ("Income", "Income"),
        ("Expense", "Expense"),
        ("Equity", "Equity"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


# -----------------------------
# JOURNAL ENTRY (HEADER)
# -----------------------------
class JournalEntry(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    entry_date = models.DateField()
    reference = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    posted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.posted and self.pk:
            raise ValidationError("Posted journal entries cannot be modified.")

    def __str__(self):
        return f"JE-{self.id} | {self.entry_date}"


# -----------------------------
# JOURNAL ENTRY LINE (HEART)
# -----------------------------
class JournalEntryLine(models.Model):
    journal_entry = models.ForeignKey(
        JournalEntry,
        related_name="lines",
        on_delete=models.CASCADE
    )
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    debit = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    credit = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    vat_applicable = models.BooleanField(default=False)

    def clean(self):
        if self.debit > 0 and self.credit > 0:
            raise ValidationError("A line cannot have both debit and credit.")
        if self.debit == 0 and self.credit == 0:
            raise ValidationError("Either debit or credit must be greater than zero.")

    def __str__(self):
        return f"{self.account.name} | D:{self.debit} C:{self.credit}"


# -----------------------------
# VAT TRANSACTION (OMAN – 5%)
# -----------------------------
class VATTransaction(models.Model):
    VAT_TYPES = [
        ("Input", "Input VAT"),
        ("Output", "Output VAT"),
    ]

    journal_line = models.OneToOneField(
        JournalEntryLine,
        on_delete=models.CASCADE
    )
    vat_type = models.CharField(max_length=10, choices=VAT_TYPES)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("5.00"))
    vat_amount = models.DecimalField(max_digits=14, decimal_places=2)

    def __str__(self):
        return f"{self.vat_type} VAT - {self.vat_amount}"
