
eval "$(/opt/homebrew/bin/brew shellenv)"

export PYENV_ROOT="$HOME/.pyenv"
typeset -U path PATH
[[ -d "$PYENV_ROOT/bin" ]] && path=("$PYENV_ROOT/bin" $path)
[[ -d "$PYENV_ROOT/shims" ]] && path=("$PYENV_ROOT/shims" $path)
[[ -d "$HOME/.local/libexec/notebooklm" ]] && path=("$HOME/.local/libexec/notebooklm" $path)

# Added by Obsidian
export PATH="$PATH:/Applications/Obsidian.app/Contents/MacOS"
