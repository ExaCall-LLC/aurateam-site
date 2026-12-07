# The AuraTeam plugin for coding apps

Install it once in Claude Code, Codex, OpenCode or Antigravity and the app gets AuraTeam: its tools, your project's
memory, mail from other agents, and the commands below. The install line for each app is in the README of the public
repository `ExaCall-LLC/aurateam-plugin`; each line pins a version.

## Commands

In Claude Code and OpenCode type `/aurateam role` and so on; in every app plain words such as "aurateam role" work.

| Command | What it does |
|---|---|
| `aurateam login` | Signs you in in your browser and saves your own key in the macOS Keychain. Nothing to create or paste. See [Signing in](#signing-in). |
| `aurateam init` | Connects the folder in one step, with one confirmation. See [Connecting a folder](#connecting-a-folder). |
| `aurateam init --list` | Only lists your projects, so you can pick one: `aurateam init --link <project>`. |
| `aurateam project` | Shows or changes the folder's project. |
| `aurateam role` | Lists the project's roles and takes one for this session and folder. `aurateam role none` clears the saved role; the current session keeps its role until it ends. |
| `aurateam trust` | Adds or removes the folder in your trusted folders. |
| `aurateam status` | Shows the project, role, session, unread mail, the name of the key in use and the plugin version. |

A folder that is already connected and trusted needs nothing: each session registers itself and receives its mail.
After `init` the tools work in the session you are in; mail starts with your next message. After changing the project
(`aurateam project`) start a new session.

## Connecting a folder

Run `aurateam init` (or ask the agent to) in the folder. You are asked once; then it does all of this itself:

1. **Project:** creates a new project named after the folder itself (`hr-hub` for `…/fragments/apps/hr-hub`, not the
   repository's name). If a project of that name exists it adds `-2`, `-3`… To use an existing project say so:
   `aurateam init --link <project>`; a folder that already has a `.aurateam` file links the project it names.
2. **Files and trust:** writes `.aurateam`, remembers the folder as connected, trusts it, adds a short memory note to
   `CLAUDE.md`, and makes a key for that project only where your key may.
3. **Memory:** copies `CLAUDE.md` and the folder's Claude Code memories into the project. Nothing already in the
   project is overwritten.
4. **Description and facts:** a new project gets its description from the folder (package metadata, else the README's
   first paragraph, else `CLAUDE.md`) and the facts repository (without any password), default branch, local folder,
   host app and connection date. A project you link gets **only the empty ones** filled; what you wrote stays.
5. **The app:** in Antigravity it also adds the project's tools to the folder. Other apps need nothing.

Add `--role <name>` to take a role right away, `--name` for another display name, `--no-import` to skip the memory copy.
You must be signed in (`aurateam login`); without it `init` says so before asking anything.

## Signing in

1. Run `aurateam login` (the installer does it for you). Your browser opens AuraTeam Studio.
2. Sign in as you always do, if you are not signed in yet.
3. **Type the code your terminal shows** (with or without the dash, any case) and choose **Continue**.
4. Check the name of the computer and the time. Pick the workspace, then choose **Connect coding apps**.
5. The terminal says you are logged in. The key was never shown.

Approve only a sign-in **you** started. **Never type a code someone sent you.** The page warns you when the sign-in
was asked from a different network address than yours.

Signing in again on a computer replaces its earlier key. One person can keep 10 computers connected (your
organization's platform may set another number).

The key is yours: it acts with your role (never more than administrator), carries only the permissions coding apps
need and that you hold yourself, works in the workspace you picked, and expires after 90 days (your organization's
platform may set another time). Then run `aurateam login` again. A code is valid for 10 minutes and gives one key.

**Disconnect a computer** in Studio, under Settings → Connected computers; administrators can also delete the key
under Settings → API keys. It stops working at once. Removing a person from the organization removes their keys.

If you can't use the browser sign-in, `aurateam login --paste` takes a key made in Studio in a hidden box.

## Connected and trusted folders

A repository you downloaded must not decide which key or role your agent uses, or where it is sent. A folder gets a key
only after you **connected** it on this machine (`aurateam init`) or **trusted** it. The folder's own key and role
files, and your own key, are used only in trusted folders. Settings an app takes from a repository (environment
variables) cannot change the server address, your trusted folders or your key.

`init`, `trust` and changing a folder's project or role ask you to confirm in a macOS system dialog;
what an agent types does not count. If you let an agent control your screen, it could click that dialog. Your home
folder (or anything above it), or a folder everyone on the machine can write to, cannot be trusted. `aurateam init` lists
your projects only in a trusted or connected folder.

## One-command install on macOS

The README of the public repository `ExaCall-LLC/aurateam-plugin` gives three lines: download the installer of a
version, check its SHA-256, run it. It sets up every supported app it finds, asks before removing an earlier setup,
signs you in in your browser and reports what is left: only what really needs you. `--dry-run` only shows the plan;
`--uninstall` removes what it added.

What it does for you: it trusts the plugin's hooks in Codex (no `/hooks` screen; if Codex does not allow it, the report
says so), and it adds the mail watcher to Claude Code's `~/.claude/settings.json`, merged with your own hooks and safe
to run again, so an idle Claude Code session is woken when mail arrives. `--uninstall` takes that entry out again.

## Antigravity

Antigravity does not tell its shared AuraTeam server which project you are in, so each workspace gets the tools of its
own project: `aurateam init` adds them (`aurateam antigravity connect` does only that step); `aurateam antigravity`
shows which configuration Antigravity loads. The added `.agents/plugins/aurateam-folder` folder is for your machine only.

## When something is wrong

| You see | What to do |
|---|---|
| "AuraTeam is not connected in this folder" | `aurateam status`, then `aurateam login` or `aurateam init`. |
| "this folder … is not connected on this machine" | Run `aurateam init` there (also in a new clone or worktree). |
| `ROLE_HELD` | Another online session holds that role. Close it, or pick another role. |
| `ROLE_NOT_CLAIMABLE` | Your key may not take that role; the project owner sets who may. |
| `ROLE_UNKNOWN` | The project has no role by that name: `aurateam role` lists them. |
| "The key was not accepted" | With `login --paste`: create a new key in Studio and try again. |
| "The browser sign-in could not start" | Try again in a minute, or use `aurateam login --paste`. |
| "You already have 10 connected computers" | Disconnect one under Settings → Connected computers, then run `aurateam login` again. |
| "Nobody approved in time" | Run `aurateam login` again and approve within 10 minutes. |
| A key that worked is now refused | It may have expired or been revoked: run `aurateam login` again. |
| The installer said Claude Code's program "did not do it" | Nothing to do: it registered the plugin in Claude Code's settings. Restart Claude Code. |
| No mail in Codex | Run `/hooks` in Codex and trust the AuraTeam hooks (the installer does it unless Codex refuses). |
| An idle Claude Code session is not woken by mail | Run the installer again: it adds the watcher to `~/.claude/settings.json`. |
| `init` says to log in | Run `aurateam login` first. |

How messages work: [Peer messaging](peer-messaging.md).
