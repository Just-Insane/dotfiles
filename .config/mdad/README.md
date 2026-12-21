# MDAD local configuration

This directory is the tracked, secret-free source for Evie's
`matrix-docker-ansible-deploy` configuration.

- `matrix.cloudhub.social/vars.yml` contains ordinary editable Ansible values
  and BSM environment lookups, never secret values.
- `matrix.cloudhub.social/secret-keys.txt` is the allowlist of BSM objects that
  `~/.local/bin/matrix-ansible-bsm` may inject into an Ansible process.
- The BSM project is `Matrix Bootstrap`
  (`7d21a45b-e63a-4177-9020-b48701662eda`).
- This is a portable template. The Mac currently has a separate private
  inventory. Leave that inventory in place. The wrapper rejects a separate
  inventory and creates a symlink only when the inventory path is absent.

Edit the template in this directory. Never copy a rendered inventory into
dotfiles. Run `python3 ~/.config/mdad/check-template.py` before committing.
On a fresh installation, provision every allowlisted name in the intended
BSM project and verify access before using `matrix-ansible-bsm`. Missing
lookups must fail closed. Validate in a separate checkout before deployment.

Adding or rotating a secret is a deliberate BSM operation: update the object in
the `Matrix Bootstrap` project, add its key to `secret-keys.txt` when new, and reference it
from `vars.yml` with `lookup('ansible.builtin.env', ..., default=undef())`.

Before pushing dotfiles, scan the complete Git history:

```sh
gitleaks git ~/.cfg --log-opts='--all' --redact=100
```

The GitHub workflow performs the same class of scan on every push and pull
request. Never dismiss a finding until the candidate value is confirmed to be
non-sensitive.
