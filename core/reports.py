from django.db.models import Sum
from .models import Account, JournalEntryLine


def trial_balance(company):
    result = []

    accounts = Account.objects.filter(company=company)

    for account in accounts:
        totals = JournalEntryLine.objects.filter(
            account=account,
            journal_entry__company=company,
            journal_entry__posted=True
        ).aggregate(
            total_debit=Sum('debit'),
            total_credit=Sum('credit')
        )

        debit = totals['total_debit'] or 0
        credit = totals['total_credit'] or 0

        result.append({
            "account": account.name,
            "type": account.type,
            "debit": debit,
            "credit": credit,
            "balance": debit - credit
        })

    return result
