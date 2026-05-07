import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
    plugins: [react()],
    // --- START OF FIX ---
    define: {
        // This fixes the "global is not defined" error from sockjs-client
        global: 'window',
    },
    // --- END OF FIX ---
    server: {
        port: 3000,
        proxy: {
            '/api': {
                target: 'http://localhost:8080',
                changeOrigin: true,
            },
        },
    },
});