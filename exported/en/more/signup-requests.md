# Sign-up requests

The "Sign up" form on platform.aurateam.ai only collects a person's details. **No account is created.** A platform admin reads the request in the admin portal (**Customers › Sign-up requests**) and, if they want to, invites the person. This page is for the platform operator.

## What a person sends

Name, work email, company, country, an optional phone number (international format, like `+966500000000`), what they want to build (10 to 1000 characters), the language of the form (`ar` or `en`) and their agreement to be contacted. Every field is checked; a request without the agreement is refused.

## Working the list

- The list shows new requests first (filter by status, search by name, email or company).
- **Open** shows the whole request. Set the status (**New**, **Contacted**, **Invited**, **Rejected**) and write notes.
- **Invite** opens the new-organization form filled from the request (the company, the person's name, email, language and phone). Check it and create the organization: the request is then marked **Invited** and linked to the organization it became. Nothing is sent before you press create.
- The request holds personal data: only platform admins see it, and it is not written to any log.

## Protection and settings (Platform settings › Identity › Sign-up requests)

| Setting | Default | What it does |
|---|---|---|
| `identity.signup_enabled` | on | Off closes the form (the API answers 503). |
| `identity.signup_per_ip_per_hour` | 5 | Requests one address may send an hour; past it 429. |
| `identity.signup_per_email_per_day` | 3 | Requests one email may have stored a day. The email is not verified, so past it a request looks accepted and is simply not stored (nobody is locked out, nobody learns of the limit). |
| `identity.signup_max_open` | 5000 | Most requests that are new or contacted; past it the form closes (503) until the list is worked through. |
| `identity.signup_retention_days` | 180 | New and rejected requests are deleted this many days after they arrived; invited ones keep only their id, status and organization (the personal details are cleared); contacted ones stay until you decide. 0 keeps everything. |
| `identity.signup_purge_batch_size` | 500 | How many requests one cleaning step handles. |
| `identity.signup_max_request_bytes` | 16384 | The largest request the form route accepts; a bigger one is refused (413). |
| `identity.signup_notify_url` | empty | An https webhook told "a request arrived (country X)": never a name or an email. Empty: the request is only in the list. |

Behind a reverse proxy, set `platform.trusted_proxies` so each visitor has their own address. If it is not set, the per-address limit is skipped (with a warning in the log) rather than becoming one limit for everyone. A notification address must be an https address. A hidden field (`website`) is a trap for bots: a request that fills it looks accepted and stores nothing. If the counter store (Redis) is down, the form closes instead of opening.
