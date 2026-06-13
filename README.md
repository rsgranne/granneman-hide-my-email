# hme — Hide My Email from the command line

`hme` creates, lists, and removes iCloud+ "Hide My Email" aliases without digging
through System Settings. It talks to the same private iCloud service that
iCloud.com's settings page uses (via [pyicloud](https://github.com/picklepete/pyicloud)),
so it keeps working across macOS releases — there's no UI to break.

## How this was built

This tool was “vibe coded,” so it was built in close collaboration with an AI coding assistant (Claude Code). That label undersells the reality, though. Every design decision, behavior, edge case, naming choice, & line of the public interface was driven, reviewed, tested, & signed off by me. I treated the AI as a power tool; I was the one holding it & directing how it did its work.

If software built this way bothers you, that’s a completely legitimate position, & you should not use this tool. There are other Hide My Email tools out there.

One ground rule for the issue tracker: real bug reports & thoughtful pull requests are genuinely welcome. Issues whose only purpose is to object to the use of AI will be closed without comment.

## Requirements

- macOS with an **iCloud+** subscription (Hide My Email requires iCloud+).
- [`uv`](https://docs.astral.sh/uv/) — `brew install uv`.
- [`fzf`](https://github.com/junegunn/fzf) (optional, for the fuzzy picker) — `brew install fzf`. Without it, `hme list` prints a plain table.

## Install

```bash
brew install uv          # once, if you don't have it
uv tool install git+https://github.com/rsgranne/granneman-hide-my-email
```

This exposes `hme` as a normal command. Update later with
`uv tool upgrade hide-my-email`.

To hack on it instead, clone the repo and install from the working copy:

```bash
git clone https://github.com/rsgranne/granneman-hide-my-email
uv tool install ./granneman-hide-my-email
```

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

## Demo

<!-- TODO: drop an asciinema cast or GIF of `hme new` here. -->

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

## A note on support

This is a one-person side project that I'm sharing in case it's useful to
someone else — it is **not** a supported product. It comes with **no warranty**
of any kind (see [LICENSE](LICENSE)).

I genuinely don't mind bug reports, and a clear, focused pull request is always
welcome. Just please be kind and keep your expectations modest: I maintain this
in my spare time, replies may be slow, and I can't promise fixes, features, or a
response at all. Because it rides an **unofficial, undocumented** iCloud API,
Apple can change things and break it at any time; if that happens I'll fix it
when I can. Be cool, and enjoy. 🙂

## License

[MIT](LICENSE) © 2026 R. Scott Granneman
