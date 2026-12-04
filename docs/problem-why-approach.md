# Problem, why, approach

**The problem.** In broker-channel mortgage lending, most underwriting time goes on work that isn't judgment: sorting documents, re-keying numbers, chasing missing paperwork and writing up exceptions. Brokers wait, files bounce back and forth, and underwriters have less time for the hard calls.

**Why I chose it.** It's a regulated, high-stakes workflow where AI has to earn trust: people must keep every decision, policy has to be exact, and value has to be proven, not claimed.

**My approach.** AI at four workflow points (intake, missing documents, file summary, exceptions), plain rules for policy, people for decisions. A confidence gate keeps unsure numbers away from underwriters, every number links to its document, one reviewed request goes to the broker, and exceptions are drafted and routed by authority. A pilot against a control group measures adoption, effort, cycle time, rework, risk and cost, with a verdict rule and guardrails. It runs as SQL on DuckDB in the browser, with the same SQL tested in Python.
