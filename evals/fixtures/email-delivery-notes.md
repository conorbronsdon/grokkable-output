# Raw working notes

Task from user: "password reset emails aren't arriving, look into it"

- last 7 days: 1,250 reset emails sent, 75 not delivered, so about 5% failing
- of the 75: 48 bounced from one provider (mailbox.example), 19 had typos in the address, 11 unknown
- mailbox.example bounces say "sender policy check failed". Our SPF record is missing the IP of the new mail server, which was added on the 3rd. All 48 bounces are after the 3rd
- added the IP to the SPF record at 10:20 today
- since then: 4 reset emails to mailbox.example, all delivered
- average delivery time dropped from 80 s to 60 s after the fix, 33% faster. No idea why, might just be time of day
- the failed 75 have not been resent
- didn't check other kinds of email (invoices, receipts), they go through the same server
