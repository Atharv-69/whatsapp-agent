# Security, Multi-Tenancy & Data Privacy

## 1. Multi-Tenant Isolation
- Every database entity contains a `business_id` foreign key.
- FastAPI dependency `get_current_business_context` resolves the authenticated tenant from JWT token and optional `X-Business-ID` header.
- Cross-tenant access attempts return `403 Forbidden` or `404 Not Found`.

## 2. Authentication & Credential Storage
- Direct bcrypt hashing with random salt for passwords.
- Meta System User Access Tokens are encrypted and masked in the UI.
- Webhook signature validation uses HMAC SHA-256 against Meta App Secret.

## 3. Data Retention & Privacy (DPDP Act Compliance)
- 90-day retention policies for customer conversation histories.
- Data minimization: Only necessary contact information (WhatsApp ID, name, commercial qualification data) is stored.
- Audit logs record all administrative actions with timestamp, user ID, and IP address.
