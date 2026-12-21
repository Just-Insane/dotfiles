# MCPJungle least-privilege profiles

This directory is tracked by the bare dotfiles repository at `~/.cfg`.
It contains only secret-free MCPJungle group definitions and local validation
helpers. Do not add client tokens, Cloudflare Access credentials, tunnel
credentials, registry databases, logs, or AI-client configs containing secrets.

## Scope on Mac Studio

These eight groups describe the legacy desktop setup. The running Mac uses
satellite, host, executor and status groups with different membership. Do not
apply these files to the running registry or use them as a permissions backup.
The short OmniFocus registration in `of.json` remains in use for nested routes.
The legacy `macos.json` targets the local 4.1.0 overlay built with
`~/.local/bin/install-mcp-macos-lazy-contact-cache`. The running registry uses a
separately managed build. Installing the legacy overlay does not switch builds.

## Legacy profiles

| Profile | Intended use | Deliberately absent |
|---|---|---|
| `read-mostly` | Always-on daily route: non-sensitive reads, research, and isolated browser inspection | Secrets, host commands, external writes and destructive actions |
| `approved-actions` | Sensitive reads, routine writes, host control, and destructive actions; clients must prompt for every call | Nothing intentionally excluded; upstream credentials still define scope |
| `charm-dev` | GitHub intelligence and isolated browser testing | Personal data, infrastructure, GitHub writes |
| `charm-maintenance` | Issue, PR, Actions, release, and advisory triage | Comments, edits, merge, admin, workflow dispatch |
| `charm-maintenance-change` | Short-lived approved collaboration actions | Merge, delete, admin, workflow dispatch |
| `security-research` | Disposable web research | Credentials, host execution, personal data |
| `personal-admin` | Task and calendar overview | Mail, messages, contacts, writes, vault |
| `cloud-infrastructure-read` | Infrastructure inventory | Mutations, SSH, unscoped Cloudflare access |

The group generator classifies enabled tools from a compatible registry.
All infrastructure operator calls require approval, including inventory reads.
The archived D2, OpenFeature, Matrix notifier and Matrix server registrations
and their group entries have been removed. Group names alone cannot restrict
arguments, repositories, rooms or vault paths. Enforce those limits upstream.

## Offline validation

```sh
cd ~/.config/mcpjungle/profiles
python3 -B validate_profiles.py mcpjungle-groups
```

This checks the group definitions. Adding `--db` compares a compatible SQLite
registry with the templates and should report drift on the current Mac.
Only use `apply_groups.sh` with a reviewed, backed-up legacy target.
Keep per-call approval on the actions route.

## Credential dependencies

The local portal and Cloudflare service relays read scoped credentials through
`vault-runtime-secret`. Provision the private CA, AppRole files and local Vault
tunnel separately. The legacy GitHub, Hetzner, Matrix and Sentry adapters need
a working Bitwarden Secrets Manager machine account in Keychain. Verify access
before reusing them. The GitHub LaunchAgent has been retired.

## Historical portal and VPS notes

The Cloudflare MCP Portal endpoints are:

- `https://mcp-read.gauthier.id/mcp?codemode=search_and_execute`
- `https://mcp-actions.gauthier.id/mcp?codemode=search_and_execute`

Both portals use Code Mode and the `mcp-relay-service-token-only` Access
policy. The read portal contains the `read-mostly` MCPJungle group plus three
Home Assistant reads. The actions portal contains the `approved-actions` group
plus 21 Home Assistant controls, including destructive tools. The current split
is 194 automatic tools and 268 approval-gated tools. Clients must treat every
call to the actions portal as approval-gated.

`~/.local/bin/mcp-portal-relay read|actions` is the secret-safe stdio adapter
for local clients. It retrieves the Cloudflare Access service-token values from
the local Vault helper at runtime; credentials must not be copied into tracked
configuration.

Codex uses `default_tools_approval_mode = "auto"` for the read adapter and
`default_tools_approval_mode = "prompt"` for the actions adapter. Claude Code,
Claude Desktop/Cowork, and VS Code use the same two adapters; their global or
session permission mode must remain approval-oriented rather than bypass or
auto-accept mode.

Service MCPs must not also be registered directly in clients. Sentry,
Cloudflare, GitHub, and the other remote services enter through MCPJungle and
Cloudflare so calls share one policy and audit path. Local product runtime
plumbing remains local by design: Codex's Node/browser/computer-use bridges and
Claude's built-in Design MCP do not provide a parallel route to these services.
The legacy broad `mcp-portal.gauthier.id` Portal has been retired.

## VPS fallback and Cloudflare SSH

The secret-free VPS deployment source is in `vps/`. The live isolated stack on
the Matrix VPS uses PostgreSQL, MCPJungle Enterprise, Prometheus, and a
Cloudflare Tunnel, with no MCP, database, or metrics ports published on the
host. A validated root-only database backup runs daily.

Cloudflare SSH uses separate human and machine applications:

- `ssh-vps.gauthier.id` and `ssh-desktop.gauthier.id` render browser terminals
  after human Access login.
- `ssh-agent-vps.gauthier.id` and `ssh-agent-desktop.gauthier.id` accept only
  the dedicated agent service token. `~/.local/bin/cloudflare-ssh-proxy` reads
  the VPS credential from Keychain and the desktop credential from Vault.
- `matrix-vps-cf` and `desktop-cf` are the corresponding OpenSSH aliases.

The existing SSH MCP reaches the VPS through the local
`cloudflare-ssh-listener` on `127.0.0.1:2222`; it no longer connects to the
public VPS SSH address directly. Public port 22 remains a break-glass path until
the Hetzner firewall inventory and an interactive browser login are verified.

The browser applications each have a Cloudflare short-lived SSH certificate
CA. The VPS trusts its CA for the `evie` Unix account; the existing root key is
retained only as break glass. The desktop CA and sshd drop-in are tracked under
`profiles/ssh/`; run `install-cloudflare-desktop-ssh-ca` interactively to install
them because macOS requires an administrator password. Cloudflare derives the
browser certificate principal from the Access identity, so use `evie`, not
`root`, in both browser terminals.

Both MCP portals have Secure Web Gateway routing enabled. Tool calls have been
verified through each portal and the corresponding upstream requests appear in
Gateway HTTP logs. Cloudflare's native MCP Portal Logs view still returns no
rows; treat that as an unresolved structured-telemetry issue rather than as an
absence of Gateway audit data.

## Artifact-return semantics

An MCP tool can produce an artifact without persisting it. D2 accepts source
text, compiles in memory, and returns SVG or PNG bytes in an MCP image content
block; the calling agent may then save those bytes in its own authorized
workspace. Its optional `file_path` refers to the MCP host, and server-side
output writes remain disabled.

Playwright similarly returns screenshot bytes to the caller, but its upstream
implementation also creates output files. The server therefore runs with a
private working/output directory capped at 100 MiB. Relative filenames cannot
escape that directory, and unrestricted filesystem access remains disabled.

## Audit status — 2026-07-14

Representative live calls succeeded through Cloudflare Code Mode for all 19
registered services after repairing Cloudflare Gateway CA trust and refreshing
Plaud OAuth. Cloudflare account access was confirmed against the account that
contains `gauthier.id` and the other expected zones. The SSH actions route
successfully reached the Matrix VPS through the Cloudflare listener.

Matrix MCP discovery and profile reads work. Its E2EE diagnostic confirms a
locally verified, cross-signed device with all three private cross-signing keys
cached and 3,118 backup sessions restored. The client nevertheless logs
repeated duplicate one-time-key uploads, indicating stale local key-upload
state and avoidable log/database churn rather than a Portal, MCPJungle,
Traefik, homeserver-routing, or message-decryption failure. Rotating the Matrix
MCP device or resetting its crypto store must be handled separately with a
backup because that operation can affect device trust.
