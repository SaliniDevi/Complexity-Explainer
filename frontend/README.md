# Complexity Explainer - Frontend

A modern React-based single-page application for analyzing code complexity with real-time syntax highlighting and intelligent insights.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Environment Variables](#environment-variables)
- [Installation](#installation)
- [Running Locally](#running-locally)
- [Building for Production](#building-for-production)
- [Deployment to Vercel](#deployment-to-vercel)
- [Project Structure](#project-structure)
- [Custom Theme](#custom-theme)
- [API Integration](#api-integration)
- [Troubleshooting](#troubleshooting)

## Overview

The frontend provides an intuitive interface for developers to:
- Write or paste code in a professional Monaco editor
- Select from 6 supported programming languages
- Submit code for complexity analysis
- View detailed results including explanations, scores, risk levels, and refactoring suggestions
- Experience a clean, responsive UI with smooth animations

## Features

- ✅ **Monaco Editor Integration**: VS Code-quality editor with syntax highlighting
- ✅ **Multi-Language Support**: Java, Python, JavaScript, C#, SQL, YAML
- ✅ **Real-Time Validation**: Client-side validation before submission
- ✅ **Loading States**: Visual feedback during analysis
- ✅ **Risk Color Coding**: Green (Low), Amber (Medium), Red (High)
- ✅ **Responsive Design**: Works seamlessly on desktop and mobile
- ✅ **Error Handling**: Graceful error boundaries and user-friendly messages
- ✅ **Character Counter**: Shows code length with warnings for large snippets
- ✅ **Accessibility**: ARIA labels and keyboard navigation support

## Technology Stack

- **React 18.2.0** - Modern UI library with hooks
- **TypeScript 5.2.2** - Type-safe development
- **Vite 5.0.0** - Lightning-fast build tool and dev server
- **TailwindCSS 3.3.5** - Utility-first CSS framework
- **Monaco Editor 4.6.0** - VS Code editor component
- **Axios 1.6.2** - Promise-based HTTP client
- **React Query 5.8.4** - Data fetching and state management
- **ESLint** - Code quality and consistency

## Environment Variables

All configuration is managed through environment variables. Vite exposes variables prefixed with `VITE_` to the client.

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8000` |

### Setup Instructions

#### Step 1: Create Environment File

```bash
# Copy the example file
cp .env.example .env
```

#### Step 2: Configure Variables

Edit `.env` and set your backend API URL:

```bash
# Local development
VITE_API_URL=http://localhost:8000

# Production example
# VITE_API_URL=https://api.your-domain.com
```

#### Step 3: Validate Configuration

The application automatically validates environment variables at startup. If `VITE_API_URL` is missing or invalid, the app will fail to start with a clear error message.

You can also manually validate:

```bash
npm run validate-env
```

### Environment Files

- `.env` - Local development (not committed to git)
- `.env.example` - Template with all variables (committed to git)
- `.env.local` - Local overrides (not committed to git)
- `.env.production` - Production configuration (not committed to git)

**Note**: Environment variables are embedded at build time. Changes require a rebuild.

For detailed configuration documentation, see [ENV_CONFIG.md](./ENV_CONFIG.md).

## Installation

### Prerequisites

- **Node.js 18+** (LTS recommended)
- **npm** or **yarn** package manager
- Backend API running (see backend README)

### Step 1: Navigate to Frontend Directory

```bash
cd frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install all dependencies listed in `package.json`:
- React and React DOM
- Monaco Editor
- Axios and React Query
- TailwindCSS and PostCSS
- TypeScript and type definitions
- ESLint and plugins

### Step 3: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your backend API URL
# Required: VITE_API_URL
```

## Running Locally

### Development Server

Start the Vite development server with hot module replacement:

```bash
npm run dev
```

The application will be available at:
- **Frontend**: http://localhost:5173
- **Network**: http://[your-ip]:5173 (accessible from other devices)

The dev server features:
- ⚡ Instant hot module replacement (HMR)
- 🔍 TypeScript type checking
- 🎨 TailwindCSS with JIT compilation
- 📝 ESLint integration

### Development with Backend

To run the full stack locally:

```bash
# Terminal 1: Start backend (from project root)
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload

# Terminal 2: Start frontend (from project root)
cd frontend
npm run dev
```

Or use Docker Compose from the project root:

```bash
# Start both frontend and backend
docker-compose up -d

# View logs
docker-compose logs -f frontend

# Stop services
docker-compose down
```

### Linting

Check code quality and style:

```bash
npm run lint
```

Fix auto-fixable issues:

```bash
npm run lint -- --fix
```

## Building for Production

### Build Command

Create an optimized production build:

```bash
npm run build
```

This command:
1. Runs TypeScript compiler (`tsc`) for type checking
2. Builds optimized bundle with Vite
3. Outputs to `dist/` directory

Build output includes:
- Minified JavaScript bundles
- Optimized CSS with purged unused styles
- Compressed assets (images, fonts)
- Source maps for debugging

### Build Configuration

The build is configured in `vite.config.ts`:
- Code splitting for optimal loading
- Tree shaking to remove unused code
- Asset optimization and compression
- Environment variable injection

### Preview Production Build

Test the production build locally:

```bash
npm run preview
```

This serves the `dist/` directory at http://localhost:4173

### Build Output Structure

```
dist/
├── index.html              # Entry HTML file
├── assets/
│   ├── index-[hash].js     # Main JavaScript bundle
│   ├── index-[hash].css    # Compiled CSS
│   └── [other-assets]      # Images, fonts, etc.
└── vite.svg                # Favicon
```

## Deployment to Vercel

Vercel is the recommended platform for deploying the frontend. It provides:
- Automatic deployments from Git
- Global CDN distribution
- Instant rollbacks
- Preview deployments for pull requests

### Method 1: Vercel Dashboard (Recommended)

#### Step 1: Connect Repository

1. Visit [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "Add New Project"
3. Import your Git repository (GitHub, GitLab, or Bitbucket)
4. Select the repository containing your project

#### Step 2: Configure Project

**Framework Preset**: Vite

**Root Directory**: `frontend` (if deploying from monorepo)

**Build Settings**:
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Install Command**: `npm install`

#### Step 3: Set Environment Variables

In the "Environment Variables" section, add:

| Name | Value |
|------|-------|
| `VITE_API_URL` | `https://your-backend-api.com` |

**Important**: Set this for all environments (Production, Preview, Development)

#### Step 4: Deploy

Click "Deploy" and wait for the build to complete. Vercel will:
1. Install dependencies
2. Run the build command
3. Deploy to global CDN
4. Provide a production URL (e.g., `your-app.vercel.app`)

### Method 2: Vercel CLI

#### Install Vercel CLI

```bash
npm install -g vercel
```

#### Login to Vercel

```bash
vercel login
```

#### Deploy from Command Line

```bash
# From frontend directory
cd frontend

# Deploy to preview environment
vercel

# Deploy to production
vercel --prod
```

#### Set Environment Variables via CLI

```bash
# Add production environment variable
vercel env add VITE_API_URL production

# Add preview environment variable
vercel env add VITE_API_URL preview
```

### Method 3: Git Integration (Automatic Deployments)

Once connected to Vercel:

1. **Push to main branch** → Automatic production deployment
2. **Open pull request** → Automatic preview deployment
3. **Merge PR** → Automatic production deployment

### Post-Deployment

#### Verify Deployment

1. Visit your Vercel URL
2. Open browser DevTools → Network tab
3. Submit a code analysis
4. Verify API requests go to correct backend URL

#### Custom Domain

1. Go to Project Settings → Domains
2. Add your custom domain
3. Configure DNS records as instructed
4. Wait for SSL certificate provisioning

#### Environment Variables

To update environment variables after deployment:

1. Go to Project Settings → Environment Variables
2. Edit or add variables
3. Redeploy for changes to take effect

### Deployment Checklist

- [ ] Backend API is deployed and accessible
- [ ] `VITE_API_URL` points to production backend
- [ ] CORS is configured on backend to allow frontend domain
- [ ] Build completes without errors
- [ ] All environment variables are set
- [ ] Custom domain configured (if applicable)
- [ ] SSL certificate is active
- [ ] Test full user workflow on production

### Alternative Deployment Platforms

The frontend can also be deployed to:

**Netlify**:
```bash
# Build command: npm run build
# Publish directory: dist
```

**GitHub Pages**:
```bash
# Requires base path configuration in vite.config.ts
```

**AWS S3 + CloudFront**:
```bash
# Upload dist/ to S3 bucket
# Configure CloudFront distribution
```

**Docker**:
```bash
# Use provided Dockerfile.dev or create production Dockerfile
docker build -t complexity-frontend .
docker run -p 80:80 complexity-frontend
```

## Project Structure

```
frontend/
├── src/
│   ├── components/           # React components
│   │   ├── CodeEditor.tsx    # Monaco editor with language selector
│   │   ├── AnalysisForm.tsx  # Form with validation and submission
│   │   ├── ResultsDisplay.tsx # Results with risk color coding
│   │   ├── ErrorBoundary.tsx # Error boundary wrapper
│   │   ├── index.ts          # Component exports
│   │   └── README.md         # Component documentation
│   ├── services/             # API service layer
│   │   ├── api.ts            # Axios instance and API methods
│   │   └── index.ts          # Service exports
│   ├── types/                # TypeScript type definitions
│   │   ├── index.ts          # Type exports
│   │   └── README.md         # Type documentation
│   ├── hooks/                # Custom React hooks
│   │   └── .gitkeep
│   ├── config/               # Configuration modules
│   │   ├── env.ts            # Environment variable validation
│   │   └── index.ts          # Config exports
│   ├── App.tsx               # Main application component
│   ├── main.tsx              # Application entry point
│   ├── index.css             # Global styles with Tailwind
│   └── vite-env.d.ts         # Vite type definitions
├── public/                   # Static assets
│   └── vite.svg
├── .env.example              # Example environment variables
├── .gitignore                # Git ignore rules
├── index.html                # HTML entry point
├── package.json              # Dependencies and scripts
├── tsconfig.json             # TypeScript configuration
├── tsconfig.node.json        # TypeScript config for Node
├── vite.config.ts            # Vite configuration
├── tailwind.config.js        # TailwindCSS configuration
├── postcss.config.js         # PostCSS configuration
├── ENV_CONFIG.md             # Environment configuration guide
├── SETUP.md                  # Setup summary
└── README.md                 # This file
```

## Custom Theme

The application uses a custom TailwindCSS theme configured in `tailwind.config.js`.

### Risk Level Colors

```javascript
risk: {
  low: '#10b981',      // Green - Low complexity
  medium: '#f59e0b',   // Amber - Medium complexity
  high: '#ef4444',     // Red - High complexity
}
```

### Primary Brand Colors

Blue color palette (50-900 shades) for UI elements.

### Custom Features

**Font Families**:
- Sans: Inter (primary UI font)
- Mono: Fira Code (code display)

**Custom Shadows**:
- `shadow-soft`: Subtle elevation
- `shadow-medium`: Standard elevation
- `shadow-strong`: Prominent elevation

**Custom Animations**:
- `fade-in`: Smooth fade-in effect
- `slide-up`: Slide up from bottom
- `pulse-slow`: Slow pulsing effect

### Usage Example

```tsx
// Risk level badge
<span className="bg-risk-low text-white px-3 py-1 rounded">
  Low Risk
</span>

// Animated card
<div className="animate-fade-in shadow-medium">
  Content
</div>
```

## API Integration

The frontend communicates with the FastAPI backend via REST API.

### API Service Layer

Located in `src/services/api.ts`, the service layer provides:

```typescript
// Analyze code
const result = await analyzeCode(code, language);

// Type-safe request/response
interface AnalyzeRequest {
  code: string;
  language: SupportedLanguage;
}

interface AnalyzeResponse {
  explanation: string;
  score: number;
  risk: 'Low' | 'Medium' | 'High';
  suggestions: string;
  analysisId: string;
}
```

### Endpoints Used

**POST /api/analyze**
- Submit code for analysis
- Returns complexity metrics and insights

**GET /health** (optional)
- Check backend health status
- Used for connection testing

### Error Handling

The API service handles:
- Network errors (connection refused, timeout)
- HTTP errors (400, 500, 503)
- Validation errors (empty code, invalid language)
- Unexpected errors (malformed responses)

All errors are transformed into user-friendly messages.

### Request Interceptors

- Adds `Content-Type: application/json` header
- Logs requests in development mode

### Response Interceptors

- Extracts data from response
- Transforms error responses
- Logs errors in development mode

## Troubleshooting

### Common Issues

#### 1. Environment Variable Not Found

**Error**: `VITE_API_URL is not defined`

**Solution**:
```bash
# Ensure .env file exists
cp .env.example .env

# Add the variable
echo "VITE_API_URL=http://localhost:8000" >> .env

# Restart dev server
npm run dev
```

#### 2. API Connection Refused

**Error**: `Network Error` or `ERR_CONNECTION_REFUSED`

**Solution**:
- Ensure backend is running: `curl http://localhost:8000/health`
- Check `VITE_API_URL` matches backend address
- Verify CORS is configured on backend
- Check firewall/network settings

#### 3. Module Not Found

**Error**: `Cannot find module 'react'`

**Solution**:
```bash
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

#### 4. TypeScript Errors

**Error**: `Type 'X' is not assignable to type 'Y'`

**Solution**:
```bash
# Check TypeScript version
npm list typescript

# Reinstall type definitions
npm install --save-dev @types/react @types/react-dom

# Clear TypeScript cache
rm -rf node_modules/.cache
```

#### 5. Build Fails

**Error**: `Build failed with errors`

**Solution**:
```bash
# Check for TypeScript errors
npm run build

# Fix linting issues
npm run lint -- --fix

# Clear Vite cache
rm -rf node_modules/.vite
npm run build
```

#### 6. Monaco Editor Not Loading

**Error**: Blank editor or loading spinner

**Solution**:
- Check browser console for errors
- Ensure `@monaco-editor/react` is installed
- Verify no Content Security Policy blocking scripts
- Try clearing browser cache

#### 7. Styles Not Applied

**Error**: Unstyled or broken layout

**Solution**:
```bash
# Rebuild TailwindCSS
npm run build

# Check tailwind.config.js content paths
# Ensure all component files are included
```

#### 8. Vercel Deployment Fails

**Error**: Build fails on Vercel

**Solution**:
- Check build logs in Vercel dashboard
- Verify `VITE_API_URL` is set in environment variables
- Ensure Node.js version matches local (18+)
- Check build command is `npm run build`
- Verify output directory is `dist`

### Getting Help

- **Check browser console**: Press F12 → Console tab
- **Check network requests**: F12 → Network tab
- **Enable debug mode**: Set `LOG_LEVEL=DEBUG` in backend
- **Review API docs**: http://localhost:8000/docs
- **Check backend health**: http://localhost:8000/health

### Performance Tips

1. **Code Splitting**: Vite automatically splits code for optimal loading
2. **Lazy Loading**: Consider lazy loading Monaco Editor for faster initial load
3. **Image Optimization**: Use WebP format for images
4. **CDN**: Vercel automatically serves assets from global CDN
5. **Caching**: Configure cache headers for static assets

## Additional Documentation

- [Environment Configuration](ENV_CONFIG.md) - Detailed environment setup
- [Setup Summary](SETUP.md) - Initial setup checklist
- [Component Documentation](src/components/README.md) - Component usage guide
- [Backend README](../backend/README.md) - Backend setup and API docs
- [Deployment Guide](../DEPLOYMENT.md) - Full stack deployment

## Requirements

This frontend implementation satisfies:
- **Requirement 10.1**: Environment variable configuration
- **Requirement 2.1**: Monaco editor with syntax highlighting
- **Requirement 1.1-1.5**: Code submission and result display
- **Requirement 9.5**: User-friendly error messages

## License

See the main project README for license information.

## Contributing

See the main project README for contribution guidelines.
