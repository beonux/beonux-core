# The usual names lead to the modern tools, for a person at a prompt. A script keeps the
# originals. bash and zsh have the same in /etc/profile.d/90-beonux-rust-userland.sh.
set -gx EDITOR nvim
set -gx VISUAL nvim
set -gx TERMINAL beonux-terminal
# bat writes the text and leaves; it opens no page of its own.
set -gx BAT_PAGING never

status is-interactive; or return 0

# Modern tools do not know the options of the ones they stand in for, and what they write
# is made for eyes. So a modern tool answers a plain command on a screen. The program that
# was named runs for an option, such as "ps aux" or "cat -v", and for a pipe or a file.
# The two read a sign such as | or ( in a search differently: there grep itself answers.
function _beonux_run
    set -l new $argv[1]
    set -l old $argv[2]
    set -l words $argv[3..]
    if not isatty stdout
        command $old $words
    else if test $old = grep; and string match -qr -- '[^A-Za-z0-9 _-]' "$words[1]"
        command $old $words
    else if string match -qr -- '^[-+]' $words
        command $old $words
    else if contains $old ps find; and set -q words[1]
        command $old $words
    else if test $new = fd
        # find shows every file, also a hidden one and one that git ignores.
        command fd --hidden --no-ignore
    else if test $new = difft
        # diff says by its status whether two files differ.
        command difft --exit-code $words
    else
        command $new $words
    end
end

# The modern tool, and the command that it stands in for.
function _beonux_prefer
    set -l new $argv[1]
    set -l old $argv[2]
    command -q $new; or return 0
    if command -q $old
        function $old --wraps $old --inherit-variable new --inherit-variable old
            _beonux_run $new $old $argv
        end
    else
        function $old --wraps $new --inherit-variable new
            command $new $argv
        end
    end
end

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
if command -q eza
    alias ll 'eza -la'
    alias la 'eza -a'
    alias lt 'eza --tree'
end
command -q xh; and alias http xh
command -q trash-put; and alias rm trash-put
command -q nvim; and alias vim nvim; and alias vi nvim
command -q yazi; and alias fm yazi
command -q lazygit; and alias lg lazygit
command -q tldr; and alias help tldr
# The image has no manuals. A person who adds them gets them.
command -q tldr; and not command -q man; and alias man tldr

command -q mise; and mise activate fish | source
command -q atuin; and atuin init fish | source
command -q starship; and starship init fish | source
command -q zoxide; and zoxide init --cmd cd fish | source
