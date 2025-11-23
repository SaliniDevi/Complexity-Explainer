import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig(({ mode }) => {
  // Load env file based on `mode` in the current working directory.
  // Set the third parameter to '' to load all env regardless of the `VITE_` prefix.
  const env = loadEnv(mode, process.cwd(), '')

  return {
    plugins: [react()],
    server: {
      host: true,
      port: 5173,
    },
    // Define environment variables that should be available
    define: {
      __APP_VERSION__: JSON.stringify(process.env.npm_package_version),
    },
    // Explicitly expose environment variables (Vite does this by default for VITE_ prefix)
    envPrefix: 'VITE_',
  }
})
