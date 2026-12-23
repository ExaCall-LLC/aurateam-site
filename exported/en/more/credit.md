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

A call that is already connected finishes even if the balance reaches zero; **no new call starts** at or below zero (when AuraTeam's accounts would serve any of its parts), so calls already admitted may finish and take the balance a little below zero.

Top-ups are made by ExaCall's billing system after payment; they appear in the ledger as `top_up`.
