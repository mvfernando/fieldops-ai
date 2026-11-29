# Authentication and credential handling

## Current repository state

There is no application authentication implementation yet. The local checkout
has no source code, routes, middleware, database, frontend, or token handling.
The GitHub repository is only a source-control destination; it is not an
application identity provider. Therefore there is no existing request flow or
credential mechanism to describe as implemented.

## Planned MVP boundary

The product specification explicitly excludes user accounts and complex RBAC
from the MVP. The planned local demo is therefore unauthenticated at the
application layer. This must be confirmed before M1; it is not safe to imply
that users, sessions, or permissions already exist.

The only planned secret in the first provider integration is the NVIDIA API
credential. It belongs in a backend environment variable such as
`NVIDIA_API_KEY`, never in browser JavaScript, HTML, committed files, URLs,
client-visible errors, or logs. `.env.example` contains an empty placeholder
only.

## Planned component flow (not implemented)

```text
Browser
  -> FastAPI route (/api/analyse)
  -> request validation and upload checks
  -> provider abstraction
       -> mock provider (default, no credential)
       -> NVIDIA provider (future, backend-only API key)
  <- validated analysis draft
```

The browser should never call NVIDIA directly. The backend should construct the
provider request, apply timeouts and safe error handling, validate the returned
Pydantic model, and return only the safe structured result. A provider failure
must not reveal the API key, authorization header, raw sensitive prompt, or
private image path.

## Tokens and sessions

No application session tokens, refresh tokens, cookies, OAuth flow, or login
endpoints exist or are planned for M1. If authentication is later added, it
requires a separate confirmed design covering identity provider, session
lifetime, storage, CSRF/CORS policy, revocation, account deletion, and RBAC;
those decisions must not be inferred from this empty repository.

## GitHub access used for this audit

Repository inspection used the connected GitHub integration for the
authenticated account. That connection is an external development tool
credential, not part of the FieldOps AI runtime. No GitHub token was read,
copied, logged, or placed in the repository. No GitHub write or push was made
in this audit.
