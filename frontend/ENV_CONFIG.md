# Environment Configuration Guide

## Overview

The frontend application uses environment variables for configuration. This document explains how to set up and validate your environment configuration.

**Requirements:** 10.1, 10.4

## Required Environment Variables

### `VITE_API_URL`

The URL of the backend API server.

- **Required:** Yes
- **Format:** Valid HTTP/HTTPS URL
- **Local Development:** `http://localhost:8000`
- **Production Example:** `https://api.your-domain.com`

## Setup Instructions

### 1. Create Environment File

Copy the example environment file:

```bash
cp .env.example .env
```

### 2. Configure Variables

Edit `.env` and set the required variables:

```bash
VITE_API_URL=http://localhost:8000
```

### 3. Validate Configuration

The application will automatically validate environment variables at startup. If any required variables are missing or invalid, the application will fail to start with a clear error message.

You can also manually validate your configuration:

```bash
npm run validate-env
```

## Environment Files

- `.env` - Local development configuration (not committed to git)
- `.env.example` - Template with all required variables (committed to git)
- `.env.local` - Local overrides (not committed to git)
- `.env.production` - Production configuration (not committed to git)

## How It Works

### Validation at Startup

The application validates environment variables when the configuration module is imported:

```typescript
import { config } from './config/env';

// config.apiUrl is guaranteed to be valid
```

### Validation Rules

1. **Presence Check:** All required variables must be defined and non-empty
2. **Format Check:** URLs must be valid HTTP/HTTPS URLs
3. **Fail Fast:** Application will not start if validation fails

### Type Safety

TypeScript type definitions ensure compile-time type safety:

```typescript
// frontend/src/vite-env.d.ts
interface ImportMetaEnv {
  readonly VITE_API_URL: string;
  // ... other variables
}
```

## Troubleshooting

### Error: "Missing required environment variables"

**Cause:** One or more required environment variables are not set.

**Solution:**
1. Ensure `.env` file exists in the frontend directory
2. Check that all required variables are defined
3. Verify there are no typos in variable names

### Error: "Invalid VITE_API_URL format"

**Cause:** The API URL is not a valid URL or uses an unsupported protocol.

**Solution:**
1. Ensure the URL starts with `http://` or `https://`
2. Check for typos in the URL
3. Verify the URL format is correct (e.g., `http://localhost:8000`)

### Error: "API URL configuration is missing"

**Cause:** The `VITE_API_URL` variable is not set or is empty.

**Solution:**
1. Add `VITE_API_URL` to your `.env` file
2. Ensure the value is not empty or just whitespace

## Deployment

### Vercel

Set environment variables in the Vercel dashboard:

1. Go to Project Settings → Environment Variables
2. Add `VITE_API_URL` with your production API URL
3. Deploy

### Docker

Pass environment variables when running the container:

```bash
docker run -e VITE_API_URL=https://api.your-domain.com your-image
```

Or use a `.env` file:

```bash
docker run --env-file .env.production your-image
```

## Best Practices

1. **Never commit `.env` files** - They may contain sensitive information
2. **Always update `.env.example`** - When adding new variables
3. **Use different values per environment** - Development, staging, production
4. **Validate early** - The application validates on startup to catch issues early
5. **Document all variables** - Keep this guide up to date

## Security Notes

- Environment variables are embedded in the build at build time
- Do not store sensitive secrets in frontend environment variables
- Frontend environment variables are visible to users in the browser
- Only use environment variables for configuration, not secrets

## References

- [Vite Environment Variables Documentation](https://vitejs.dev/guide/env-and-mode.html)
- Requirements: 10.1, 10.4
