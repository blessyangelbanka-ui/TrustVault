# TrustVault — Threat Model

## Assets to Protect

- User credentials and sessions.
- Uploaded private documents.
- Document-sharing permissions.
- Audit records and their integrity.
- User identity and access history.

## Potential Threats and Mitigations

| Threat | Mitigation |
|---|---|
| Unauthorized document access | Server-side permission checks |
| Password exposure | Password hashing |
| Session theft | Secure session handling and expiration |
| CSRF attacks | CSRF token validation |
| Unauthorized downloads | Separate view and download permissions |
| Continued access after revocation | Check active permissions on every new request |
| Audit record modification | SHA-256 hash-linked audit entries |
| Unauthorized file path access | Generated storage keys and path validation |

## Security Boundaries

The frontend is not trusted to enforce permissions. All sensitive authorization decisions are performed by the backend.

Documents are stored privately and served only after authorization checks.

## Known Limitations

- A recipient may retain a document downloaded before revocation.
- View access cannot prevent screenshots or external copying.
- A database administrator with sufficient privileges may rewrite the entire hash chain.
- Independent signed checkpoints, protected backups, HTTPS, and production security monitoring are recommended before deployment.

## Security Testing

The development test process covered:

1. Owner document access.
2. View-only download denial.
3. Download permission.
4. Revocation of recipient access.
5. Audit event recording.
6. Audit-chain integrity verification.

The tested development database passed hash-chain verification for 14 entries.