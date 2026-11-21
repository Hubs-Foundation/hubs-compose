# syntax=docker/dockerfile:1
ARG NODE_VERSION=18

FROM node:${NODE_VERSION}
COPY files/host-network-root.crt /usr/local/share/ca-certificates/xepa-network.crt
RUN update-ca-certificates
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/xepa-network.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
HEALTHCHECK CMD curl -f http://localhost:7000/meta || exit 1
RUN apt-get update && apt-get install -y \
  python3-pip \
  && rm -rf /var/lib/apt/lists/*
COPY files/conditional-npm-ci /usr/local/bin/conditional-npm-ci
COPY files/dev-perms.pub.pem /etc/perms.pub.pem
CMD ["npm", "start"]
