# Credit: your prepaid AuraTeam balance

When AuraTeam's own accounts serve your agents (the default), what they use is paid from a **prepaid balance in Saudi
riyals (SAR)**. Work that uses **your own provider keys** is never charged here.

## What is charged

- **Runs and voice turns**: the model's cost in US dollars × the exchange rate (3.75 SAR per USD) × (1 + the provider fee).
- **Calls**: the voice cost in the same way, plus a **platform fee per second** of the call (shown per minute). The platform fee covers AuraTeam's infrastructure, so it is charged on **every** call, also when your own keys serve it; only the model and voice cost is skipped for own keys.
- Each charge is one **ledger** line that names the run or call that caused it. A run or call is never charged twice.
- **A call that was cut off** (a platform restart, a crash, or a failure while saving it) is charged from its start to its last saved moment, never for longer. It shows as `interrupted`, and its `interrupted_charge` says what was charged. If the call is completed afterwards, only the difference is added, so the credit history can then show two booking lines for that call.
- New organizations get a **trial credit** once. Your platform administrator sets the rate, the fee, the call fee and
  the trial amount (Settings → Credit).

**Rounding.** Amounts are kept exactly (to a millionth of a riyal) and shown rounded to the halala (two decimals). Each charge is converted from dollars once, rounding half up.

## See the balance and the ledger

Owners and admins see both in AuraTeam Studio, or through the API:

```bash
curl "$AURATEAM_BASE_URL/v1/credit" -H "Authorization: Bearer $AURATEAM_API_KEY"
curl "$AURATEAM_BASE_URL/v1/credit/ledger?kind=deduction&limit=20" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`level` tells how the balance stands: `0` fine, `1` low, `2` urgent, `3` zero or less. The last run that finishes may
take the balance a little below zero.

## When the balance is zero

Your platform administrator chooses what happens (`at_zero`):

- **stop**: runs and calls served by AuraTeam are refused with `402 CREDIT_EXHAUSTED` until the balance is topped up.
- **fall_back_to_own_keys**: if you added your own provider key (Providers), it serves the work instead.

A call that is already connected finishes even if the balance reaches zero (unless [credit is held for calls](#credit-held-for-outbound-calls), below); **no new call starts** at or below zero (when AuraTeam's accounts would serve any of its parts), so calls already admitted may finish and take the balance a little below zero.

### Credit held for outbound calls

A platform switch, **off** unless your administrator turned it on for your organization. With it on, an outbound call only uses credit that is there:

- A call is dialled only when the balance covers its first two minutes on top of what running calls still need. Otherwise it is refused with `402 CREDIT_EXHAUSTED` (the message says whether the credit is used up, or in use by running calls), or `503 CREDIT_UNAVAILABLE` when the balance could not be checked.
- A charge that could not be booked yet is already counted: a new call cannot use that part of the balance.
- A running call is checked while it goes on. When the balance can no longer carry it, the agent says a short goodbye and hangs up. The person called is told nothing about money or your account. The call's record and `call.ended` say `ended_by: "credit_exhausted"`.
- A call that [waits](../voice/outbound-calls.md#a-call-that-waits) (`expires_at`) is different. A new one without credit is still refused at once. One already accepted that finds no credit when its turn comes (or whose credit is all taken by running calls) stays `waiting` with `wait_reason: CREDIT_EXHAUSTED`, is checked again like any waiting call, and becomes `missed` with that reason when `expires_at` passes. Without the switch, a waiting call that finds no credit ends `failed`.
- An organization billed afterwards can be marked by the platform administrator as allowed to go below zero: while the hold is switched on for it, nothing of it (calls, the agent runs behind them, text runs) is refused or ended for its balance. Switching the hold off also refuses such an organization below zero again.

What is not held:

- Inbound calls, and the second part of a call that was resumed (after keypad digits or a played sound).
- A call that was cut off (a restart or a crash): its held credit frees itself after a short while, and it is charged later.
- The pipeline engine is held at the platform's estimated cost per minute, not at the price of each of its parts.

Top-ups are made by ExaCall's billing system after payment; they appear in the ledger as `top_up`.
