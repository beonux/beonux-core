# Packaging what is in beonux-core

For people who make a package for a distribution. Nothing is released yet.

**The system itself is not a package.** beonux-core builds one image of a whole system. A person writes it to a USB stick and starts it. A distribution has no use for that file.

**The installer stays with the image.** `beonux-install` erases a disk and writes the running Beonux to it. On another system it would have nothing to write.

**`beonux-ctl` can be packaged.** It says how a Beonux computer stands. It has no crate of anybody else, and builds with Rust 1.85 and Python 3.

## What you take

The source at a signed tag. [VERIFYING.md](VERIFYING.md) shows how to check it.

```sh
cargo build --release --locked --manifest-path cli/beonux-ctl/Cargo.toml
make install DESTDIR=/the/folder/of/your/package PREFIX=/usr
```

`make uninstall` with the same two words takes the same files out, each by its name. It deletes no folder.

| File below the prefix | What it is |
| :--- | :--- |
| `bin/beonux-ctl` | The program |
| `share/man/man1/beonux-ctl.1` | Its manual page, written from what `beonux-ctl --help` prints |
| `share/bash-completion/completions/beonux-ctl` | What Bash offers on Tab |
| `share/zsh/site-functions/_beonux-ctl` | The same for Zsh |
| `share/fish/vendor_completions.d/beonux-ctl.fish` | The same for Fish |

## Recipes to begin with

| System | Recipe |
| :--- | :--- |
| Debian and Ubuntu | [pkg/debian](../pkg/debian/control) |
| Fedora | [pkg/fedora](../pkg/fedora/beonux-ctl.spec) |
| Arch Linux | [pkg/arch](../pkg/arch/PKGBUILD) |

They take the archive that GitHub makes from the tag. GitHub builds each package in a container of its system with every change to it, installs it, asks the program for its version, and takes it away. The image of Beonux has [a recipe of its own](../packages/beonux-ctl/PKGBUILD).

`beonux-ctl update` needs [beonux-upgrade](https://github.com/beonux/beonux-upgrade). The other commands work without it, and say what they cannot find.

## Licence

`beonux-ctl` is under `MIT OR Apache-2.0`. Both texts are in `LICENSES/`.
