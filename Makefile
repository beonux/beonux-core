PROFILE ?= x86-64-v3
VERSION ?= 0.0.1

.PHONY: help check fuzz-replay test coverage rustdoc bench docs build build-dux-greeter test-vm clean

help:
	@echo "Beonux Engineering & Build Targets:"
	@echo "  make check              Validate shell scripts, PKGBUILD, and security invariants"
	@echo "  make fuzz-replay        Try the kept inputs of the fuzzers again (part of make check)"
	@echo "  make test               Run full Rust + Python unit & regression test suites"
	@echo "  make bench              Run performance & generator latency benchmarks"
	@echo "  make test-vm            Boot Beonux in QEMU + OVMF + swtpm (PROFILE=$(PROFILE))"
	@echo "  make test-vm CASE=...   Test signin, update, rollback or tamper on IMAGE=disk.raw (NEXT=folder)"
	@echo "  make build              Build mkosi image (PROFILE=$(PROFILE), VERSION=$(VERSION))"
	@echo "  make build-dux-greeter  Build pinned-source dux-greeter into mkosi.localrepo/"
	@echo "  make install            Install beonux-ctl alone, with its manual page (PREFIX=/usr/local)"
	@echo "  make clean              Remove build outputs and caches"

check:
	@python3 scripts/check-diagrams.py
	@python3 scripts/check-readme.py
	@python3 scripts/check-name.py
	@python3 scripts/check_names.py
	@python3 -I scripts/check_links.py
	@python3 -I scripts/check_form.py
	@python3 -I scripts/check_inventory.py
	@python3 -I scripts/check_snippets.py
	@python3 -I scripts/check_versions.py
	@python3 -I scripts/complexity_check.py
	@python3 -I scripts/dependency_count.py
	@python3 scripts/ecosystem.py check
	@bash scripts/check.sh
	@$(MAKE) -s fuzz-replay

# The inputs that the fuzzers start from, and each one that ever found a fault. It needs no fuzzer.
fuzz-replay:
	@for crate in beonux-ctl beonux-install; do cargo test -q --manifest-path "cli/$$crate/Cargo.toml" --test replay || exit 1; done

rustdoc:
	@RUSTDOCFLAGS="-D warnings" cargo doc --manifest-path cli/beonux-ctl/Cargo.toml --no-deps
	@RUSTDOCFLAGS="-D warnings" cargo doc --manifest-path cli/beonux-install/Cargo.toml --no-deps
	@RUSTDOCFLAGS="-D warnings" cargo doc --manifest-path tools/kyber-judge/Cargo.toml --no-deps

coverage:
	@bash scripts/coverage.sh
	@python3 scripts/coverage.py 100

test: check rustdoc
	@python3 -m unittest discover -s tests -v
	@cargo clippy --manifest-path cli/beonux-ctl/Cargo.toml --all-targets -- -D warnings
	@cargo test --manifest-path cli/beonux-ctl/Cargo.toml --all-targets
	@cargo clippy --manifest-path cli/beonux-install/Cargo.toml --all-targets -- -D warnings
	@cargo clippy --manifest-path tools/kyber-judge/Cargo.toml --all-targets -- -D warnings
	@cargo test --manifest-path cli/beonux-install/Cargo.toml --all-targets
	@cargo test --manifest-path tools/kyber-judge/Cargo.toml --all-targets

docs:
	@bash scripts/build-manual.sh

bench:
	@bash scripts/bench.sh

# With CASE, test one promise of the disk image IMAGE; NEXT is the folder of a newer build.
test-vm:
ifdef CASE
	@python3 scripts/test-vm.py "$(CASE)" "$(IMAGE)" build/test-vm $(if $(NEXT),--next "$(NEXT)")
else
	@bash scripts/test-vm.sh "$(PROFILE)" --gui
endif

build-dux-greeter:
	@bash scripts/build-dux-greeter.sh

build:
	@bash scripts/build-local.sh "$(PROFILE)" "$(VERSION)"

clean:
	@rm -rf mkosi.output mkosi.builddir mkosi.cache mkosi.localrepo

.PHONY: lean
lean:
	@PATH="$$HOME/.elan/bin:$$PATH" bash -c 'cd proofs && lake build'

.PHONY: sbom
sbom:
	@python3 scripts/sbom.py --verify

.PHONY: release-image release-bundle
release-image:
	@bash scripts/build-release-image.sh "$(PROFILE)" "$(VERSION)" "$(OUTPUT)"

release-bundle:
	@bash scripts/sign-release-bundle.sh "$(VERSION)" "$(V3_OUTPUT)" "$(ZEN_OUTPUT)" "$(OUTPUT)"
