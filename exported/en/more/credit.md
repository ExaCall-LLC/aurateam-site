# Credit: your prepaid AuraTeam balance

When AuraTeam's own accounts serve your agents (the default), what they use is paid from a **prepaid balance in Saudi
riyals (SAR)**. Work that uses **your own provider keys** is never charged here.

## What is charged

- **Runs and voice turns**: the model's cost in US dollars × the exchange rate (3.75 SAR per USD by default) × (1 + the provider fee).
- **Calls**: the voice cost in the same way, plus a **platform fee per second** of the call (shown per minute), counted on the smaller of the voice provider's reported usage, when it reports one, and the call's `duration_seconds`: closing connections is never counted. The voice cost charged counts no engine time beyond that length. The platform fee covers AuraTeam's infrastructure, so it is charged on **every** call, also when your own keys serve it; only the model and voice cost is skipped for own keys.
- Each charge is one **ledger** line that names the run or call that caused it. A run or call is never charged twice.
- **A call that was cut off** (a platform restart, a crash, or a failure while saving it) is charged from its start to its last saved moment, never for longer. It shows as `interrupted`, and its `interrupted_charge` says what was charged. If the call is completed afterwards, only the difference is added, so the credit history can then show two booking lines for that call.
- New organizations get a **trial credit** once. Your platform administrator sets the rate, the fee, the call fee and
  the trial amount (Settings → Credit).

**Rounding.** Amounts are kept exactly (to a millionth of a riyal) and shown rounded to the halala (two decimals). Each charge is converted from dollars once, rounding half up.

## See the balance and the ledger

The credit is the organization's money. Its owners and admins see it, in AuraTeam Studio or through the API, and so
does an API key of the whole organization with the admin role and the `credit:read` scope. It is your role in the
organization that counts, not your role in a company: a company's own people and admins, and keys limited to a company,
workspace or project, are answered `403` (when work is refused they get `CREDIT_EXHAUSTED`, with no amounts).

```bash
curl "$AURATEAM_BASE_URL/v1/credit" -H "Authorization: Bearer $AURATEAM_API_KEY"
curl "$AURATEAM_BASE_URL/v1/credit/ledger?kind=deduction&limit=20" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The result is in `data`, and every amount is a decimal **string** (for example `"120.500000"`), not a number;
`enabled: false` means credit is switched off and nothing is deducted. The answer holds `balance`, `credit_line` (0 for a prepaid organization), `available` (the balance plus the line,
never below 0) and `level`: `0` fine, `1` low, `2` urgent, `3` nothing left. `available` does not take off credit held
by running calls or charges not booked yet. The last run that finishes may take the balance a little past the limit.

## Credit line: billed monthly

The platform operator can give an organization a **credit line** in SAR. It then keeps working while the balance is
below zero, down to the line, and is billed monthly. Only the operator sets or removes it; you see it, read only.

Wherever this page says that something happens at zero, with a line it happens when nothing is left: balance plus line
is zero or less. A line of 500 SAR means that everything goes on until the balance reaches -500.

- **Warnings.** With a line, `level` counts how much of the line is used: `1` from the platform's warning share (75% by
  default), `2` from its urgent share (90%), `3` when the line is reached. `warning_threshold` and `critical_threshold`
  are the matching balances (negative). Each time a level is reached, the organization's owners and admins get a notice
  in their Studio inbox (in a company they belong to), and the operator is told too. A level is announced again after a
  payment has taken the balance back above it.
- A line takes the place of the "may go below zero" mark described under [Credit held for outbound
  calls](#credit-held-for-outbound-calls): with a line, the line is the limit.

## Monthly statement

```bash
curl "$AURATEAM_BASE_URL/v1/credit/statement?month=2026-12" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The same people read what the organization used in a month (`used`, and `companies`: the same per company), with the
opening balance, top-ups, trial credit, adjustments and closing balance. Without `month` it is the current month. A
month starts and ends at midnight in the zone `timezone` names (Saudi Arabia time by default). A charge that could not
be booked at once is in the month it was booked in. Use that names no company shows with `company_id: null`. A past
month does not change when runs are deleted; charges booked before this was added may name no company, and are then
listed by their run's company only while that run exists. The statement is not an invoice.

## When the balance is zero

With a credit line, read this as "when the line is reached". Your platform administrator chooses what happens (`at_zero`):

- **stop**: runs and calls served by AuraTeam are refused with `402 CREDIT_EXHAUSTED` until the balance is topped up.
- **fall_back_to_own_keys**: if you added your own provider key (Providers), it serves the work instead.

A call that is already connected finishes even if the balance reaches zero (unless [credit is held for calls](#credit-held-for-outbound-calls), below); **no new call starts** at or below zero (when AuraTeam's accounts would serve any of its parts), so calls already admitted may finish and take the balance a little below zero.

### Credit held for outbound calls

A platform switch, **off** unless your administrator turned it on for your organization. With it on, an outbound call only uses credit that is there:

- A call is dialled only when what is available (the balance, plus the credit line) covers its first two minutes (by default) on top of what running calls still need. Otherwise it is refused with `402 CREDIT_EXHAUSTED` (the message says whether the credit is used up, or in use by running calls), or `503 CREDIT_UNAVAILABLE` when the balance could not be checked.
- A charge that could not be booked yet is already counted: a new call cannot use that part of the balance.
- A running call is checked while it goes on. When the balance can no longer carry it, the agent says a short goodbye and hangs up. The person called is told nothing about money or your account. The call's record and `call.ended` say `ended_by: "credit_exhausted"`.
- A call that [waits](../voice/outbound-calls.md#a-call-that-waits) (`expires_at`) is different. A new one without credit is still refused at once. One already accepted that finds no credit when its turn comes (or whose credit is all taken by running calls) stays `waiting` with `wait_reason: CREDIT_EXHAUSTED`, is checked again like any waiting call, and becomes `missed` with that reason when `expires_at` passes. Without the switch, a waiting call that finds no credit ends `failed`.
- An organization with no credit line that is billed afterwards can be marked by the platform administrator as allowed to go below zero: while the hold is switched on for it, nothing of it (calls, the agent runs behind them, text runs) is refused or ended for its balance. Switching the hold off also refuses such an organization below zero again.

What is not held:

- Inbound calls, and the second part of a call that was resumed (after keypad digits or a played sound).
- A call that was cut off (a restart or a crash): its held credit frees itself after a short while, and it is charged later.
- The pipeline engine is held at the platform's estimated cost per minute, not at the price of each of its parts.

Top-ups are made by ExaCall's billing system after payment; they appear in the ledger as `top_up`.
