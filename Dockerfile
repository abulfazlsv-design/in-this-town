# Linux x86-64. Only the upstream Blender distribution is copied from LinuxServer.
FROM linuxserver/blender@sha256:3f1b95711feff3dda7b687a35e5628e32eacb02960a09c7c022f7ce3c665daac AS blender
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
WORKDIR /opt/town
RUN --mount=type=secret,id=proxy_ca,mode=0444 set -eu; \
    if [ -f /run/secrets/proxy_ca ]; then \
      sed -i 's|http:|https:|g' /etc/apt/sources.list.d/debian.sources; \
      echo 'Acquire::https::CaInfo "/run/secrets/proxy_ca";' >/etc/apt/apt.conf.d/99buildca; \
    fi; \
    printf 'Package: src:ffmpeg\nPin: version 7:7.1.5-0+deb13u1\nPin-Priority: 1001\n' >/etc/apt/preferences.d/ffmpeg; \
    apt-get update -o APT::Update::Error-Mode=any; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ca-certificates curl unzip procps wget tini python3 python3-cryptography python3-pil python3-numpy \
      ffmpeg=7:7.1.5-0+deb13u1 flite libegl1 libgl1 libglvnd0 libopengl0 \
      libegl-mesa0 libgl1-mesa-dri libxrender1 libxfixes3 libxi6 libxkbcommon0 \
      libxrandr2 libxxf86vm1 libsm6 libxinerama1 libxcursor1 libpulse0 libdbus-1-3; \
    rm -f /etc/apt/apt.conf.d/99buildca; rm -rf /var/lib/apt/lists/*
COPY install_rhubarb.sh install_oidn.sh ./
RUN --mount=type=secret,id=proxy_ca,mode=0444 set -eu; \
    if [ -f /run/secrets/proxy_ca ]; then export CURL_CA_BUNDLE=/run/secrets/proxy_ca; fi; \
    bash install_rhubarb.sh; bash install_oidn.sh; \
    rm -rf local/tools/install.* local/oidn-install.*
COPY --from=blender /blender/ /opt/blender/
ENV PATH="/opt/blender:/opt/town/local/tools/Rhubarb-Lip-Sync-1.14.0-Linux:${PATH}" \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics,video \
    SHELL=/bin/bash PYTHONDONTWRITEBYTECODE=1
RUN useradd -u 10001 -m -s /bin/bash render && install -d -o render /work && \
    chmod -R a+rX /opt/town/local && blender --version | grep '^Blender 4.3.2$'
COPY --chown=render:render . .
COPY --chmod=0644 docker/vault.py /usr/lib/python3/dist-packages/town_vault.py
COPY --chmod=0755 docker/pod.py /usr/local/bin/town
EXPOSE 8080
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/town"]
CMD ["serve"]
