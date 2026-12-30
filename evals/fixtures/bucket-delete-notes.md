# Raw working notes

Task from user: "check if the old-uploads bucket can be deleted"

- 1.2 TB, 8.1M objects, costs $28/month
- no writes since March 2025
- access logs, last 30 days: 212 reads, all from the invoice-pdf service. It falls back to old-uploads when a PDF is missing in the new bucket
- compared a sample of 1,000 objects with the new bucket: 987 are there, 13 are not. All 13 are invoices from 2022
- versioning is off and there is no backup, so a delete can't be undone
- access logs before the last 30 days are not kept, so yearly or quarterly jobs would not show up
- plan if wanted: copy missing objects over, remove the fallback, wait, then delete. Have not written the copy script
