FROM debian:bookworm-slim

WORKDIR /app

# Install necessary pentesting tools
RUN apt-get update && apt-get install -y \
    nmap \
    hydra \
    hping3 \
    curl \
    iputils-ping \
    net-tools \
    dnsutils \
    && rm -rf /var/lib/apt/lists/*

# Copy necessary scripts and files
COPY scripts ./scripts
COPY wordlists ./wordlists

# Make all scripts executable
RUN chmod -R +x scripts