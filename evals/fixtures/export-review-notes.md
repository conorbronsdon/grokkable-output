# Export timeout: source notes and draft

## Verified state

- Large customer exports time out. 23 customers hit it last week.
- Raised the export timeout from 60 s to 300 s at 14:10. No timeouts in the two hours since.
- Normally there are about 3 timeouts a day, so two quiet hours prove little.
- Suspected cause: the export loads every row into memory. Not confirmed, no profiling done.
- The longer timeout means a stuck export now holds a worker for up to 5 minutes. There are 8 workers.
- Unit tests pass (96). Not tested with the largest customer's data.
- Decision needed: spend this sprint rewriting the export to stream rows, or wait and watch for a week.
- Recommendation: profile first, then decide.

## Draft to review and rewrite

**Export fix complete ✅**

I started by looking at the job logs, then the worker config, then the export code.
The problem was the export loading all rows into memory -> slow query -> worker
timeout -> failed export. I raised the timeout to 300 s at 14:10 and exports are
now working for all customers. This was affecting 23 customers.

**Testing**

All 96 tests pass so this is production-ready.

**Next steps**

We could rewrite the export to stream rows at some point. In short, exports are
fixed and customers can export again.
