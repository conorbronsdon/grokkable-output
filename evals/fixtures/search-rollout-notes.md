# Raw working notes

Task from user: "roll the new search service out to all customers"

- rollout is at 40% of customers. 10% on Monday, 40% on Wednesday
- error rate on new service 0.3%, old service 0.2%. Our rollback threshold is 1%
- paused at 40%: customers on the EU cluster get results without accents matched ("cafe" does not find "café"). EU is not in the 40% yet. Cause unknown, maybe the analyzer config?
- fix options: reindex EU (search team's estimate: 4 days) or ship EU on the old service for now and finish everyone else (no extra work)
- launch announcement goes out on the 15th. Only a problem if we do the EU reindex
- found by accident: the old service's API key is hardcoded in web/config.js and is readable in the browser. Not related to the rollout, not rotated
- load test only went to 60% of peak traffic, we have not tested 100%
