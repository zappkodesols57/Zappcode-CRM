# ADR 0004 — Bring-Your-Own-Key (BYOK) integrations

- **Status:** Accepted (pending business confirmation O5) · **Date:** 11/12/2026

## Context
WhatsApp Business API needs approved templates and is billed per conversation; SMS needs DLT registration; payment gateways need KYC. If our company owns one master account, one spamming tenant can get it banned and we carry billing/legal liability.

## Decision
- Each tenant connects its **own** WhatsApp Cloud API, SMTP/SendGrid, Razorpay/Stripe and Meta/Google accounts through the Plugin Store.
- Credentials are encrypted with Fernet in `TenantPluginConnection` / `ProviderConnection`; never logged or returned by the API.
- Provider adapters (`BaseWhatsAppProvider`, `BaseEmailProvider`, `BasePaymentProvider`) hide vendor differences.

## Consequences
- ✅ No telecom/payment liability for us; tenants keep their own sender reputation.
- ⚠️ Onboarding needs clear setup guides per provider.
- ⚠️ If management chooses to resell credits later, a platform-owned connection type can be added behind the same adapters.
