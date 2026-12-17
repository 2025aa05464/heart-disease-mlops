FROM mcr.microsoft.com/devcontainers/python:1-3.11-bookworm
# Remove broken Yarn apt repo (expired GPG key) so apt-get update works
RUN rm -f /etc/apt/sources.list.d/yarn*