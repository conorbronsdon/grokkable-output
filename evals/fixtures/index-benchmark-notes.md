# Raw working notes

Task from user: "orders search is slow, see if an index fixes it"

- tested on staging: index on orders(customer_id, created_at)
- search query: 2,300 ms -> 60 ms (median of 50 runs)
- staging has 4M rows, production has 26M. Did not test at production size
- building the index with the migration as written (plain CREATE INDEX) blocks all writes to orders while it runs. On staging that took 1 min 50 s. CREATE INDEX CONCURRENTLY avoids the lock but can't run inside a transaction, and our migration tool wraps every migration in one. Tool has a `transaction: false` option, not tried
- side effect: the nightly bulk import got slower on staging, 14 min -> 19 min
- migration file is written and committed on branch orders-index, not merged. Merging to main deploys migrations automatically
- did not look at other slow queries
