# hme — Hide My Email from the command line

`hme` creates, lists, and removes iCloud+ "Hide My Email" aliases without digging
through System Settings. It talks to the same private iCloud service that
iCloud.com's settings page uses (via [pyicloud](https://github.com/picklepete/pyicloud)),
so it keeps working across macOS releases — there's no UI to break.

## Requirements

- macOS with an **iCloud+** subscription (Hide My Email requires iCloud+).
- [`uv`](https://docs.astral.sh/uv/) — `brew install uv`.
- [`fzf`](https://github.com/junegunn/fzf) (optional, for the fuzzy picker) — `brew install fzf`. Without it, `hme list` prints a plain table.

## Install

```bash
brew install uv          # once, if you don't have it
uv tool install ~/bin/hide-my-email
```

This exposes `hme` as a normal command. Update later with
`uv tool upgrade hide-my-email`.

## Configure

You don't have to create the config file by hand. The first time you run a
command that needs it, `hme` prompts for your Apple ID and writes
`~/.config/hide-my-email/config.toml` for you. To (re)create it on demand — say
the file got deleted — run `hme init`.

If you'd rather write it yourself, the format is:

```toml
apple_id = "you@example.com"

# Optional — when to start warning about the 750-alias cap:
# warn_floor = 500   # start warning at this many active aliases
# warn_step  = 50    # warn each time you cross this step at/above the floor
```

Your Apple ID **password is never stored in this file** — on first run `hme`
prompts for it and saves it in the macOS Keychain. The first command also pops a
dialog for a 6-digit two-factor code; after that the session is trusted for about
two months before it asks again.

## Setting up on a new Mac (bare metal)

The **code** travels with the `~/bin` repo, but the **config and credentials do
not** — they live in `~/.config` and the macOS Keychain. On a clean machine:

1. **Prerequisites** — an iCloud+ subscription, then `brew install uv fzf`
   (`fzf` is optional; without it `hme list` prints a plain table).
2. **Clone the repo** so `~/bin/hide-my-email/` exists (part of `granne-bin`).
3. **Install** — `uv tool install ~/bin/hide-my-email`, and make sure
   `~/.local/bin` is on your PATH.
4. **Create the config** — just run `hme new` (or `hme init`); it prompts for
   your Apple ID and writes `~/.config/hide-my-email/config.toml`. This file is
   not in the repo, so it has to be recreated on each machine.
5. **Re-authenticate** — the first command prompts for your Apple ID password
   (stored in the Keychain under service `hide-my-email`) and a 6-digit 2FA
   code. Migration Assistant carries the Keychain entry over; a truly clean
   install means re-entering both.

## Commands

| Command | What it does |
|------------|------------------------------------------------------------------------|
| `hme new` | Prompts for the site's domain name, creates a new alias labelled with it, and copies the address to the clipboard. |
| `hme list` | Shows your count (`N / 750`) and opens a fuzzy picker (type to filter by label or address; Enter copies the selected address). Falls back to a printed table if `fzf` isn't installed. |
| `hme rm` | Pick an alias, confirm, and deactivate-then-delete it to reclaim headroom against the 750-alias cap. |
| `hme open` | Break-glass fallback: quits System Settings and opens the iCloud settings page, leaving you one click from Hide My Email. Needs no login. |
| `hme init` | Prompts for your Apple ID and writes the config file. Runs automatically on first use; use it directly to recreate a lost config. |

## Capacity

Apple caps you at **750** Hide My Email addresses. `hme` shows `N / 750` on every
`new` and `list`, and `hme new` warns as you approach the cap (configurable via
`warn_floor` / `warn_step`). Use `hme rm` to prune unused aliases.

## Notes

- The iCloud Hide My Email endpoints are unofficial and unsupported by Apple.
  `hme` never retries aggressively — at most one retry on a transient failure — to
  stay well clear of any abuse heuristics. If the web path ever fails, `hme open`
  gets you to the native UI.
- No special macOS privacy permissions are required: the `new` / `list` / `rm`
  commands talk to iCloud over HTTPS, and `hme open` uses only `killall` + `open`
  (no UI scripting, no Accessibility or Automation permission).
