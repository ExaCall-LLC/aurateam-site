# Platform administrators: a list of named people

This page is for the platform operator. By default, everyone who holds the platform admin permission in single sign-on can open the admin portal, and is listed (not approved) at their first sign-in. That permission can reach more people than you mean: the owners of an organization hold it for every level of that organization. Turn on **Only named platform administrators** to require a second thing: an entry on a list that somebody approved.

## Who counts

A person gets in, with the setting on, when their entry is all of: not removed, **approved by a person**, and connected to the very account they are signing in with (or, for password sign-in, a password account).

An entry can hold two things, approved one by one: a **password account** and a **single sign-on account**. Approving your own entry, or approving from a password session, approves only the password account. A single sign-on account that was attached to a password account, or to an entry you added by email, needs another listed administrator signed in with single sign-on, or the emergency account. **Detach** takes a wrong sign-in account off an entry and leaves the person on the list.

**An email address alone never counts.** Anybody who can create accounts in your organization can create one with any address. So adding somebody by email does not let that address in: the first sign-in with it is held until an administrator confirms it.

## The list (admin portal, **Platform › Administrators**)

Each entry shows the person, its status, its sign-in id and provider, how it was made and when it last signed in.

| Status | Meaning |
|---|---|
| Active | Listed and able to sign in (if they also hold the permission). |
| Waiting for first sign-in | Added by email; nobody has been confirmed for it yet. |
| Not approved | Nobody has approved it. It does not count until you press **Approve**. |
| Cannot sign in | Approved, but its sign-in no longer matches the sign-in settings, or password sign-in is off. |
| Not connected | Has no sign-in account and no password. |
| Removed | Refused. **Restore** brings it back. |

Entries made at first sign-in, password accounts that existed before and everything made by an older version start **Not approved**. Approve only the ones you know, after the person has read you the code of the sign-in you are approving. While the list is off nobody is refused, so there is no refusal page to read it from: ask the person to sign in with single sign-on (**not** with a password), open **Administrators** and read you the code on their own row, marked **You**.

Only a platform admin who may change platform settings can change the list. Only an approved administrator, or somebody signed in with a password account, can approve, confirm, restore or add by sign-in id.

## Before you turn it on

1. Check that every server runs this version. A server with an older version ignores the setting and lets everyone with the permission in.
2. Sign in with single sign-on. Make sure your own entry is approved (approve it from a password account or the emergency account if nobody is approved yet).
3. Read the list, approve the people who should have access, remove the others, and add the missing ones.
4. Press **Turn on**. The window names who keeps access and who will be refused. If anything changed while you were reading, nothing happens: read it again.

Turning it off is written to the audit log and raises an alert to the operator. Going back to an older version of AuraTeam takes the protection away.

## Adding a person

- **By email.** When they first sign in with that address (verified, and holding the permission), they see that their sign-in is waiting for approval. The entry then shows the address, the sign-in id, the provider and the time. **Before you press Confirm, ask the person to read you their code** (a call, a message). Their refusal page shows it, and it must be the same as the one on the request. If several accounts ask, all are shown; confirming one drops the others. You cannot confirm your own.
- **By sign-in id**, when you know it. The entry is approved at once and nothing waits.

With the setting off, a first sign-in with that email connects the entry straight away, and the entry is **not** approved.

## Removing a person

They are refused from their next request, including in a portal they already have open. You cannot remove yourself, and you cannot remove the last person who can sign in. Removing or detaching an approved administrator, or one with a password account, needs an approved administrator or a password session, also while the setting is off. Removing a person does not revoke organization API keys they created; revoke those in the organization.

- The same account back: **Restore**.
- The same person with a new account and the same email: **Restore** if removed, then **Detach** the old sign-in. The entry waits again; they sign in and you confirm it.
- A new email address: add a new entry.

If an entry says that too many sign-ins asked for it: confirm the one whose code the person reads you, or **Remove** and then **Restore** the entry to empty the requests, and ask the person to sign in again.

## What a refused person sees

A page saying their account is not on the list, or that it is waiting for approval, with **Use another account** and **their code**, a short text that identifies the account they signed in with. Refusals are written to the audit log, at most once per person per hour by default (`identity.platform_admin_refusal_audit_minutes`).

## Password accounts and the emergency account

With the setting on, password sign-in follows the list too: an account that is not approved, or removed, cannot sign in. The emergency account keeps working inside its window, cannot be removed here, can approve people and can turn the setting off if everyone is locked out. Only an approved administrator can turn admin password sign-in off, also while this list is off, and only while an approved single sign-on administrator remains who can approve others without a password. A change to the sign-in provider made with the server command line only prints a warning, so check the list before making one.
