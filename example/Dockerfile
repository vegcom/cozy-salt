# ty: https://github.com/mamba-org/micromamba-docker
# TODO: port to ~/git/cozy-salt/Dockerfile

ARG BIN_PREFIX=/usr/local/bin
ARG MAMBA_EXE=/bin/micromamba
ARG MAMBA_ROOT_PREFIX=/opt/conda
ARG MAMBA_USER=mambauser
ARG MAMBA_USER_ID=57439
ARG MAMBA_USER_GID=57439
ARG SALT_CLASS=minion


FROM mambaorg/micromamba:latest AS micromamba_base

FROM ubuntu:latest AS ubuntu-base

ARG BIN_PREFIX
ARG MAMBA_EXE
ARG MAMBA_ROOT_PREFIX
ARG MAMBA_USER
ARG MAMBA_USER_ID
ARG MAMBA_USER_GID
ENV BIN_PREFIX=$BIN_PREFIX
ENV DEBIAN_FRONTEND=noninteractive
ENV MAMBA_CONFIG=environment.yml
ENV MAMBA_DOCKERFILE_ACTIVATE=1
ENV MAMBA_EXE=$MAMBA_EXE
ENV MAMBA_ROOT_PREFIX=$MAMBA_ROOT_PREFIX
ENV MAMBA_USER=$MAMBA_USER
ENV MAMBA_USER_ID=$MAMBA_USER_ID
ENV MAMBA_USER_GID=$MAMBA_USER_GID
ENV TS_EXTRA_ARGS=""
ENV TS_HOSTNAME=""
ENV TS_ROUTES=""
ENV TS_ACCEPT_DNS=""
ENV TS_KUBE_SECRET=""
ENV TS_TAILSCALED_EXTRA_ARGS=""
ENV TS_LOGIN_SERVER=""
ENV TS_LOGIN_SECRET=""

COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $MAMBA_ROOT_PREFIX $MAMBA_ROOT_PREFIX
COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $MAMBA_EXE $MAMBA_EXE
COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $BIN_PREFIX/_*.sh $BIN_PREFIX/
RUN mkdir -p --mode=0755 /usr/share/keyrings && \
    apt-get update && \
    apt-get install -y --no-install-recommends curl ca-certificates gnupg tpm2-tools build-essential && \
    curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/resolute.noarmor.gpg | tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null && \
    curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/resolute.tailscale-keyring.list -o /etc/apt/sources.list.d/tailscale.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends tailscale && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* && \
    $BIN_PREFIX/_dockerfile_initialize_user_accounts.sh && \
    $BIN_PREFIX/_dockerfile_setup_root_prefix.sh
WORKDIR /workspace
COPY --chown=$MAMBA_USER:$MAMBA_USER environment.yml /tmp/environment.yml
RUN micromamba install -y -n base -f /tmp/environment.yml && \
    micromamba clean --all --yes && \
    rm -f /tmp/environment.yml
COPY --chown=$MAMBA_USER:$MAMBA_USER . .
ENTRYPOINT ["/usr/local/bin/_entrypoint.sh"]
SHELL ["/usr/local/bin/_dockerfile_shell.sh"]
CMD ["gunicorn", "-c", "app/gunicorn.conf.py", "app.main:app"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD ["bash", "-c", "curl -f http://localhost:8000/healthz || exit 1"]

FROM ubuntu-base AS minion-base-ubuntu

ARG SALT_CLASS
ENV SALT_CLASS=minion


RUN mkdir -p /etc/apt/keyrings /etc/salt/autosign_grains && \
    curl -fsSL https://packages.broadcom.com/artifactory/api/security/keypair/SaltProjectKey/public | gpg --dearmor -o /etc/apt/keyrings/salt-archive-keyring.pgp >/dev/null && \
    curl -fsSL https://github.com/saltstack/salt-install-guide/releases/latest/download/salt.sources -o /etc/apt/sources.list.d/salt.sources && \
    apt-get update && \
    apt-get install -y --no-install-recommends salt-dbg salt-minion && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

FROM minion-base-ubuntu AS master-base-ubuntu

ARG SALT_CLASS
ENV SALT_CLASS=master

RUN apt-get update && \
    apt-get install -y --no-install-recommends salt-master salt-api && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

FROM master-base-ubuntu AS syndic-base-ubuntu

ARG SALT_CLASS
ENV SALT_CLASS=syndic


FROM redhat/ubi9:latest AS rhel-base

ARG BIN_PREFIX
ARG MAMBA_EXE
ARG MAMBA_ROOT_PREFIX
ARG MAMBA_USER
ARG MAMBA_USER_ID
ARG MAMBA_USER_GID
ENV BIN_PREFIX=$BIN_PREFIX
ENV DEBIAN_FRONTEND=noninteractive
ENV MAMBA_CONFIG=environment.yml
ENV MAMBA_DOCKERFILE_ACTIVATE=1
ENV MAMBA_EXE=$MAMBA_EXE
ENV MAMBA_ROOT_PREFIX=$MAMBA_ROOT_PREFIX
ENV MAMBA_USER=$MAMBA_USER
ENV MAMBA_USER_ID=$MAMBA_USER_ID
ENV MAMBA_USER_GID=$MAMBA_USER_GID
ENV TS_EXTRA_ARGS=""
ENV TS_HOSTNAME=""
ENV TS_ROUTES=""
ENV TS_ACCEPT_DNS=""
ENV TS_KUBE_SECRET=""
ENV TS_TAILSCALED_EXTRA_ARGS=""
ENV TS_LOGIN_SERVER=""
ENV TS_LOGIN_SECRET=""

COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $MAMBA_ROOT_PREFIX $MAMBA_ROOT_PREFIX
COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $MAMBA_EXE $MAMBA_EXE
COPY --from=micromamba_base --chown=$MAMBA_USER:$MAMBA_USER $BIN_PREFIX/_*.sh $BIN_PREFIX/

RUN dnf config-manager --add-repo https://pkgs.tailscale.com/stable/rhel/10/tailscale.repo && \
    dnf update -y && \
    dnf install -y tailscale gcc gcc-c++ git && \
    dnf clean all && \
    $BIN_PREFIX/_dockerfile_initialize_user_accounts.sh && \
    $BIN_PREFIX/_dockerfile_setup_root_prefix.sh

WORKDIR /workspace
COPY --chown=$MAMBA_USER:$MAMBA_USER environment.yml /tmp/environment.yml
RUN micromamba install -y -n base -f /tmp/environment.yml && \
    micromamba clean --all --yes && \
    rm -f /tmp/environment.yml
COPY --chown=$MAMBA_USER:$MAMBA_USER . .
ENTRYPOINT ["/usr/local/bin/_entrypoint.sh"]
SHELL ["/usr/local/bin/_dockerfile_shell.sh"]
CMD ["gunicorn", "-c", "app/gunicorn.conf.py", "app.main:app"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD ["bash", "-c", "curl --connect-timeout 3 -f http://localhost:8000/healthz || exit 1"]


FROM rhel-base AS minion-base-rhel

ARG SALT_CLASS
ENV SALT_CLASS=minion

RUN curl -fsSL https://github.com/saltstack/salt-install-guide/releases/latest/download/salt.repo -o /etc/yum.repos.d/salt.repo && \
    dnf config-manager --set-disable salt-repo-* && \
    dnf config-manager --set-enabled salt-repo-latest && \
    dnf update -y && \
    dnf install -y salt-minion && \
    dnf clean all

FROM minion-base-rhel AS master-base-rhel

ARG SALT_CLASS
ENV SALT_CLASS=master

RUN dnf update -y && dnf -y install salt-master salt-api && dnf clean all


FROM master-base-rhel AS syndic-base-rhel

ARG SALT_CLASS
ENV SALT_CLASS=syndic

RUN dnf update -y && dnf -y install salt-syndic && dnf clean all

FROM fluent/fluent-bit:latest-debug AS fluent-bit-base

FROM ubuntu-base AS fluent-bit-ubuntu

ARG CONTAINER_ROLE
ENV CONTAINER_ROLE=fluent_bit

ENV PATH="/opt/fluent-bit/bin/:${PATH}"

RUN mkdir -p /etc/apt/keyrings && \
    curl https://packages.fluentbit.io/fluentbit.key | gpg --dearmor > /usr/share/keyrings/fluentbit-keyring.gpg && \
    echo "deb [signed-by=/usr/share/keyrings/fluentbit-keyring.gpg] https://packages.fluentbit.io/ubuntu/"$(grep -oP '(?<=VERSION_CODENAME=).*' /etc/os-release 2>/dev/null || lsb_release -cs 2>/dev/null)" "$(grep -oP '(?<=VERSION_CODENAME=).*' /etc/os-release 2>/dev/null || lsb_release -cs 2>/dev/null)" main" | tee /etc/apt/sources.list.d/fluent-bit.list && \
    apt-get update && \
    apt-get -y install fluent-bit && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

FROM caddy:alpine AS caddy-base
FROM ubuntu-base AS caddy-base-ubuntu

ARG CONTAINER_ROLE
ENV CONTAINER_ROLE=caddy

RUN apt-get update && \
    apt-get -y install --no-install-recommends netcat-openbsd && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY --from=caddy-base /usr/bin/caddy $BIN_PREFIX/caddy
