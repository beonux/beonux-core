# The usual names lead to the modern tools, for a person at a prompt. A script keeps the
# originals: this file gives names only to an interactive shell, and a script starts another.
# bash and zsh read it. fish has the same in /etc/fish/conf.d/90-beonux-names.fish.
# Not here: sed, because the options of sd are others.
export EDITOR="nvim"
export VISUAL="nvim"
export TERMINAL="beonux-terminal"

# bat writes the text and leaves; it opens no page of its own.
export BAT_PAGING=never

# Modern tools do not know the options of the ones they stand in for, and what they write
# is made for eyes. So a modern tool answers a plain command on a screen. The program that
# was named runs for an option, such as "ps aux" or "cat -v", and for a pipe or a file.
# The two read a sign such as | or ( in a search differently: there grep itself answers.
_beonux_run() {
    _beonux_new=$1 _beonux_old=$2
    shift 2
    if [ ! -t 1 ]; then
        command "$_beonux_old" "$@"
        return
    fi
    case "$_beonux_old ${1-}" in
        "grep "*[!A-Za-z0-9\ _-]*)
            command grep "$@"
            return
            ;;
    esac
    for _beonux_word in "$@"; do
        case "$_beonux_old $_beonux_word" in
            "$_beonux_old -"* | "$_beonux_old +"* | "ps "* | "find "*)
                command "$_beonux_old" "$@"
                return
                ;;
        esac
    done
    case "$_beonux_new" in
        # find shows every file, also a hidden one and one that git ignores.
        fd) command fd --hidden --no-ignore ;;
        # diff says by its status whether two files differ.
        difft) command difft --exit-code "$@" ;;
        *) command "$_beonux_new" "$@" ;;
    esac
}

# The modern tool, and the command that it stands in for.
_beonux_prefer() {
    command -v "$1" >/dev/null 2>&1 || return 0
    _beonux_new=$1
    command -v "$2" >/dev/null 2>&1 && _beonux_new="_beonux_run $1 $2"
    # shellcheck disable=SC2139 # Meant: the names are known now, and never change.
    alias "$2=$_beonux_new"
}

# A sign-in shell of zsh reads this twice: first through /etc/profile, where zsh plays sh and what a prompt hooks into
# is lost, then as itself, through /etc/zsh/zshrc.
_beonux_shell=$-
[ -z "${ZSH_VERSION:-}" ] || [ "$(emulate)" = zsh ] || _beonux_shell=
case "$_beonux_shell" in
    *i*)
        # The letters of a text console have no sign for the prompt. Who changed the prompt keeps their own.
        [ "$TERM" = linux ] && [ -z "${STARSHIP_CONFIG:-}" ] &&
            cmp -s "$HOME/.config/starship.toml" /usr/share/beonux/theme/starship.toml &&
            export STARSHIP_CONFIG=/usr/share/beonux/theme/starship-console.toml
        _beonux_prefer eza ls
        _beonux_prefer bat cat
        _beonux_prefer rg grep
        _beonux_prefer fd find
        _beonux_prefer dust du
        _beonux_prefer duf df
        _beonux_prefer procs ps
        _beonux_prefer btm top
        _beonux_prefer btm htop
        _beonux_prefer gping ping
        _beonux_prefer doggo dig
        _beonux_prefer difft diff
        command -v eza >/dev/null 2>&1 && alias ll='eza -la' la='eza -a' lt='eza --tree'
        command -v xh >/dev/null 2>&1 && alias http='xh'
        command -v trash-put >/dev/null 2>&1 && alias rm='trash-put'
        command -v nvim >/dev/null 2>&1 && alias vim='nvim' vi='nvim'
        command -v yazi >/dev/null 2>&1 && alias fm='yazi'
        command -v lazygit >/dev/null 2>&1 && alias lg='lazygit'
        command -v tldr >/dev/null 2>&1 && alias help='tldr'
        # The image has no manuals. A person who adds them gets them.
        command -v tldr >/dev/null 2>&1 && ! command -v man >/dev/null 2>&1 && alias man='tldr'

        if [ -n "${BASH_VERSION:-}" ]; then
            command -v mise >/dev/null 2>&1 && eval "$(mise activate bash)"
            command -v atuin >/dev/null 2>&1 && eval "$(atuin init bash)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init bash)"
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init --cmd cd bash)"
        elif [ -n "${ZSH_VERSION:-}" ]; then
            # zsh takes the keys of vi when the editor is one. A person has to ask for that: "bindkey -v".
            bindkey -e
            command -v mise >/dev/null 2>&1 && eval "$(mise activate zsh)"
            command -v atuin >/dev/null 2>&1 && eval "$(atuin init zsh)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"
            # With the keys of vi this draws the prompt again two lines too high, over the last answer.
            zle -D zle-keymap-select 2>/dev/null
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init --cmd cd zsh)"
        fi
        ;;
esac
