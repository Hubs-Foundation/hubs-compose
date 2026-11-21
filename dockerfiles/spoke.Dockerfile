# syntax=docker/dockerfile:1
ARG NODE_VERSION=16.13

FROM --platform=linux/amd64 node:${NODE_VERSION}
COPY files/host-network-root.crt /usr/local/share/ca-certificates/xepa-network.crt
RUN update-ca-certificates
COPY files/xepa-local.cert.pem /etc/ssl/certs/xepa-hubs-local.pem
RUN cat /usr/local/share/ca-certificates/xepa-network.crt /etc/ssl/certs/xepa-hubs-local.pem > /etc/ssl/certs/xepa-development-ca.pem
ENV NODE_EXTRA_CA_CERTS=/etc/ssl/certs/xepa-development-ca.pem
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
HEALTHCHECK CMD curl -fk https://localhost:9090 || exit 1
WORKDIR /code
CMD ["bash", "./scripts/run-local-reticulum.sh"]
