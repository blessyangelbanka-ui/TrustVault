# TrustVault — Secure Document Sharing Platform

## Overview

TrustVault is a secure document-sharing platform designed to give document owners control over who can access their files, what actions recipients can perform, and when access should be revoked.

Unlike ordinary file-sharing systems, TrustVault enforces permissions on the backend for every document access request and maintains a hash-linked audit trail of important activities.

## Key Features

- **User Authentication:** Account registration, login, logout, and server-managed sessions.
- **Private Document Storage:** Uploaded documents remain private by default.
- **Controlled Sharing:** Share documents with registered users using `view` or `download` permissions.
- **Server-Side Authorization:** Access permissions are checked by the backend on every request.
- **Immediate Revocation:** Owners can revoke a recipient's active access.
- **Audit Logging:** Records document uploads, sharing, revocation, views, and downloads.
- **Hash-Linked Audit Trail:** SHA-256 hashes connect audit entries and allow integrity verification.
- **Separate Owner and Recipient Views:** Users can manage their own documents and access documents shared with them.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLAlchemy-supported database |
| Authentication | Password hashing, server-side sessions, CSRF protection |
| File Handling | Private backend storage |
| Audit Integrity | SHA-256 hash chain |
| API Documentation | OpenAPI / Swagger |

## System Architecture

```text
                 USER
                  |
                  v
          React + Vite Frontend
                  |
                  v
            FastAPI Backend
                  |
       +----------+-----------+
       |          |           |
       v          v           v
 Authentication  Document   Authorization
    Service      Service      Service
       |          |           |
       +----------+-----------+
                  |
          Database + Private
             File Storage
                  |
                  v
           Audit Log Service
                  |
                  v
          SHA-256 Hash Chain
```

## Project Structure

```text
TrustVault/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   └── dependencies.py
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── private_storage/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── context/
│   │   └── services/
│   └── package.json
├── README.md
├── THREATS.md
└── .gitignore
```

## Local Setup

### Prerequisites

- Python
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TrustVault
```

### 2. Configure the backend

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
cd backend
pip install -r requirements.txt
```

Configure the backend environment variables using `.env.example` as a reference. Set a strong secret key, database configuration, and frontend origin.

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend API: `http://localhost:8000`

Swagger documentation: `http://localhost:8000/docs`

### 3. Configure the frontend

Open another terminal:

```powershell
cd TrustVault\frontend
npm install
```

Configure the frontend `.env` file:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

Start the frontend:

```powershell
npm run dev
```

Frontend: `http://localhost:5173`

### 4. Verify the application

Open the frontend and register two separate user accounts.

Test document upload, sharing, viewing, downloading, and revocation using both accounts.

## Important API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/signup` | Register |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/logout` | Logout |
| GET | `/api/v1/auth/me` | Current user |
| POST | `/api/v1/documents/upload` | Upload document |
| GET | `/api/v1/documents/` | List owned documents |
| GET | `/api/v1/documents/shared-with-me` | List shared documents |
| GET | `/api/v1/documents/{document_id}/view` | View document |
| GET | `/api/v1/documents/{document_id}/download` | Download document |
| POST | `/api/v1/documents/{document_id}/share` | Share document |
| GET | `/api/v1/documents/{document_id}/shares` | List recipients |
| DELETE | `/api/v1/documents/{document_id}/share/{recipient_id}` | Revoke access |
| GET | `/api/v1/audit/{document_id}` | Retrieve audit records |

## Security Design

- Documents are private by default.
- Passwords are stored as hashes, not plaintext.
- Session tokens are validated by the backend.
- CSRF protection is applied to applicable state-changing requests.
- Document permissions are checked on the server.
- View-only recipients cannot use the download endpoint.
- Revoked permissions are excluded from active authorization.
- Audit entries are linked using SHA-256 hashes.

## Audit Integrity Verification

TrustVault maintains audit entries containing:

- Actor ID
- Document ID
- Action
- Event details
- Previous entry hash
- Current entry hash
- Timestamp

The verification routine recalculates each entry hash and checks the previous-hash connection.

The development database passed verification for 14 audit entries during testing.

**Security limitation:** Hash chaining makes unauthorized changes detectable when the chain is independently trusted. It does not by itself prevent a privileged database administrator from rewriting the entire chain. Production deployments should add independent signed checkpoints and protected backups.

## Testing

The following functional security scenarios were tested:

1. Document owner can upload and view documents.
2. View-only recipients cannot download documents.
3. Download-permission recipients can view and download.
4. Revoked recipients cannot access documents through new requests.
5. Audit logs record the important document activities.

The audit-chain verification also passed for 14 entries in the tested database.

## Limitations

- Revocation blocks future authorized requests; it cannot erase files already downloaded by recipients.
- View permission cannot prevent screenshots or external copying.
- Local file storage is intended for development; production requires durable, access-controlled storage and backups.
- Production audit integrity requires independent checkpoints and stronger protection against privileged database modification.

## Future Enhancements

- Multi-factor authentication.
- Document expiration dates.
- Email notifications for sharing and revocation.
- Independently signed audit checkpoints.
- Cloud object storage integration.
- Automated security and API tests.
- Production deployment with HTTPS.

## Project Goal

TrustVault aims to make document sharing more controlled, accountable, and transparent through server-side authorization, immediate permission revocation, and verifiable audit records.