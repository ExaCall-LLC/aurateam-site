# Moving people to another sign-in provider

This page is for the platform operator. It re-points people who sign in with single sign-on to another sign-in provider, so each of them lands on the same AuraTeam user as before, with their chats, keys, memory and history.

## Two cases

| Case | When | What changes |
|---|---|---|
| `moved` | The organization moved at the sign-in service together with its people. Their sign-in ids did not change. | The provider of each user (and platform admin). When you move a whole organization, its sign-in links move too. |
| `new_account` | Each person has another account at the new provider. | The provider and the sign-in id of the people you name. You give each new id. Sign-in links are not changed. |

You can move a whole organization (`moved` only) or named people, by email or by current sign-in id.

## Before you start

- The new provider may have the same issuer as the old one, or be the same provider entry when only its issuer or people's accounts changed. To keep the same issuer, edit the same entry: a second entry with that issuer is refused. The issuer is always read from the provider you name. Two provider entries with one issuer must not both be active.
- The new provider must exist. If it lists more than one issuer, say which one to use (`to_issuer`).
- For `new_account`, take each person's new sign-in id from the new provider's member list.
- The organization needs a sign-in link under the new provider, or its people are told they have no access. A `moved` run for a whole organization moves the links. The other runs do not.

## Run it

Every run is a **dry run** unless you set `apply`. Read the answer before you apply it.

API (platform admins who may change platform data):

```
POST /admin/identity/repoint
{
  "case": "moved",
  "from_provider_id": "<old provider>",
  "to_provider_id": "<new provider>",
  "org_id": "<organization>",
  "apply": false
}
```

For `new_account` send `"people": [{"email": "sara@example.com", "new_subject": "<new id>"}]`.

On the server, the same thing without signing in:

```
python -m scripts.identity_repoint moved --from <old> --to <new> --org <organization> --by "<your name>"
python -m scripts.identity_repoint new-account --from <old> --to <new> --person sara@example.com=<new id> --by "<your name>"
```

Add `--apply` to make the change.

## What the answer lists

- `users`, `platform_admins`, `links`: every row that changes, with the old and new values. `company_only` marks a person known only in one company.
- `detach`: a second user that was made when the person signed in the new way too early, and holds nothing. Its sign-in is removed. The row is kept.
- `company_orgs`: each company with its own sign-in link: its name, its organization id at the sign-in service, and whether a records key is stored (`present` or `absent`, never the key). For `moved`, the move ends organization API keys: set a new one for each `present` company at the cut-over.
- `api_keys` and `devices`: the personal API keys and devices of the people moved. Nothing is revoked. Revoke them yourself when the move is finished.
- `blockers`: why nothing will be changed. `notes`: what to check.

## Blockers

| Code | What to do |
|---|---|
| `SECOND_USER_HAS_DATA`, `SECOND_ADMIN_HAS_DATA` | The second user was already used. Nothing is merged: decide which user to keep. |
| `PERSON_NOT_FOUND`, `PERSON_AMBIGUOUS`, `PERSON_TWICE`, `NEW_SUBJECT_TWICE`, `TWO_ROWS_ONE_SIGN_IN` | Correct the list of people. Use the sign-in id when an email matches two people. |
| `SUBJECT_HELD_BY_OTHER` | Someone with another email already signs in with that new id. Look the holder up by `holder_id` (the email is shortened, and two different addresses can look the same). Only if it is the same person, send `confirmations`: the blocker's `subject`, `new_subject` and `holder_id`, one entry per holder (`--confirm-holder SUBJECT NEW_SUBJECT HOLDER_ID` on the server). |
| `CONFIRMATION_UNMATCHED` | A confirmation matches no holder in this run. Remove or correct it. |
| `NO_PLATFORM_LINK` | The new provider has no platform link, so a moved platform admin could not open the admin portal. Add the link first. |
| `LINK_EXISTS` | The new provider already has a link in that place. |
| `PROVIDER_BOUND` | The new provider serves one organization only. |
| `COMPANY_HAS_OWN_ORG` | A company has its own organization at the sign-in service. It must be moved first, which `moved` does not support yet. |

With any blocker, `apply` changes nothing and answers `409 REPOINT_BLOCKED`.

## After

Everyone who was moved signs in again once.

## Undo

The answer of an applied run has a `change_id`. Undo is a dry run too unless you apply it:

```
POST /admin/identity/repoint/{change_id}/undo   {"apply": true}
python -m scripts.identity_repoint undo <change_id> --by "<your name>" --apply
```

It restores the old values. If a row changed since, nothing is restored and the answer names it. A change can be undone once.
