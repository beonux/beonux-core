# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: MIT OR Apache-2.0
#
# Install beonux-ctl by itself, for example on another Linux system. GNU make
# reads this file first; the tasks for developers come from Makefile.
#
#   make install                      to /usr/local
#   make PREFIX=$HOME/.local install  for one person
#   make DESTDIR=/tmp/stage install   for a package

include Makefile

PREFIX  ?= /usr/local
CTL     ?= cli/beonux-ctl/target/release/beonux-ctl
AT       = $(DESTDIR)$(PREFIX)
PLACES   = bin/beonux-ctl share/man/man1/beonux-ctl.1 share/bash-completion/completions/beonux-ctl \
	share/zsh/site-functions/_beonux-ctl share/fish/vendor_completions.d/beonux-ctl.fish

.PHONY: install uninstall

cli/beonux-ctl/target/release/beonux-ctl:
	@cargo build --release --locked --manifest-path cli/beonux-ctl/Cargo.toml

install: $(CTL)
	@python3 scripts/command-files.py "$(CTL)" build/command
	@mkdir -p $(foreach place,$(PLACES),"$(AT)/$(dir $(place))")
	@install -m 755 "$(CTL)" "$(AT)/bin/beonux-ctl"
	@install -m 644 build/command/man1/beonux-ctl.1 "$(AT)/share/man/man1/"
	@install -m 644 build/command/bash/beonux-ctl "$(AT)/share/bash-completion/completions/"
	@install -m 644 build/command/zsh/_beonux-ctl "$(AT)/share/zsh/site-functions/"
	@install -m 644 build/command/fish/beonux-ctl.fish "$(AT)/share/fish/vendor_completions.d/"

uninstall:
	@rm -f $(foreach place,$(PLACES),"$(AT)/$(place)")
