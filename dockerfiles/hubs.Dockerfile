# syntax=docker/dockerfile:1
ARG NODE_VERSION=22

FROM --platform=linux/amd64 node:${NODE_VERSION}
COPY files/host-network-root.crt /usr/local/share/ca-certificates/xepa-network.crt
RUN update-ca-certificates
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/xepa-network.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
COPY files/conditional-npm-ci /usr/local/bin/conditional-npm-ci
