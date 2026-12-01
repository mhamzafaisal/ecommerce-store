import { defineConfig } from 'vite';
import tailwindcss from 'tailwindcss';

export default defineConfig({
  base: './',
  esbuild: { jsx: 'automatic' },
  css: { postcss: { plugins: [tailwindcss()] } },
  build: {
    outDir: 'store/static/store/pdp',
    emptyOutDir: true,
    rollupOptions: {
      input: 'frontend/pdp.jsx',
      output: {
        entryFileNames: 'pdp.js',
        assetFileNames: ({ names }) => names.some((name) => name.endsWith('.css'))
          ? 'pdp.css'
          : 'assets/[name]-[hash][extname]',
      },
    },
  },
});
