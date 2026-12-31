FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
RUN apt-get update -qq \
    && apt-get install -y --no-install-recommends \
        build-essential ca-certificates fish git gnupg gpgv jq make mtools openssh-client openssl pandoc python3 python3-numpy python3-pil rustup zsh zstd
USER ubuntu
ENV PATH=/home/ubuntu/.cargo/bin:$PATH
# rust-code-analysis-cli measures how hard a function is to read.
RUN rustup toolchain install stable --profile minimal --component clippy \
    && cargo install --locked rust-code-analysis-cli --version =0.0.25
