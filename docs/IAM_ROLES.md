
# Google Cloud IAM Roles – Product Photo Studio

## 1. Purpose

This document describes the recommended Identity and Access Management (IAM) permissions for the Product Photo Studio application.

The principle of least privilege is followed. The application service account should receive only the permissions required for its operations.

## 2. Recommended Service Account

Service Account Name:

product-photo-studio-sa

Purpose:

Used by the application to access Google Cloud services securely.

## 3. Required IAM Roles

| Google Cloud Role | Purpose |
|---|---|
| Vertex AI User (roles/aiplatform.user) | Allows the application to access Vertex AI resources. |
| Storage Object User (roles/storage.objectUser) | Allows the application to create, read, update and delete objects in its designated Cloud Storage bucket. |

These roles should be granted only when the corresponding cloud integrations are implemented.

## 4. Optional Permissions

| Role | When Required |
|---|---|
| Logs Writer (roles/logging.logWriter) | If the application writes logs directly to Cloud Logging. |
| Secret Manager Secret Accessor (roles/secretmanager.secretAccessor) | If application secrets are stored in Secret Manager. |

## 5. Security Best Practices

1. Use a dedicated service account for the application.
2. Follow the principle of least privilege.
3. Avoid granting Owner or Editor roles.
4. Keep the Cloud Storage bucket private.
5. Never upload service account JSON keys to GitHub or public repositories.
6. Prefer Application Default Credentials or an attached service account instead of long-lived JSON keys.
7. Review IAM permissions periodically.
8. Restrict permissions to the specific project and bucket wherever possible.

## 6. Current Implementation Status

- Local BRIA background removal: Implemented.
- Vertex AI integration: Pending.
- Google Cloud Storage integration: Pending.
- Dedicated Google Cloud service account: Pending.
- IAM role assignment: Pending.

The roles documented above are recommended configurations and have not yet been assigned or verified in a Google Cloud project.

## 7. Conclusion

Using dedicated service accounts and minimum required permissions helps protect cloud resources and reduces the risk of unauthorized access.
