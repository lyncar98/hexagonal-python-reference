# Security Policy

This project is an educational reference implementation. It has no
production deployment, stores no user data, and makes no outbound network
calls at runtime.

## Reporting a vulnerability

If you believe you've found a security issue in this code (for example, in
how it might be adapted for real use), please open a private security
advisory on this repository's GitHub "Security" tab rather than filing a
public issue. We'll respond as soon as we can.

## Scope

This repository intentionally excludes authentication, persistence, and any
integration with external services, so most classes of production security
concerns (secrets management, credential storage, network hardening) do not
apply here. If you're adapting this pattern for production use, treat those
concerns as your own responsibility.
