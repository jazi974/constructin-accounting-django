from django.contrib import admin
from .models import (
    Company,
    Project,
    Account,
    JournalEntry,
    JournalEntryLine,
    VATTransaction,
)

admin.site.register(Company)
admin.site.register(Project)
admin.site.register(Account)
admin.site.register(JournalEntry)
admin.site.register(JournalEntryLine)
admin.site.register(VATTransaction)
