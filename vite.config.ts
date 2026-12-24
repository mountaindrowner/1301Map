import { defineConfig } from 'vitest/config';
export default defineConfig({
  base: './',
  // Everything goes in one script with fonts inside it, so the offline file stays a single file.
  build: { target: 'es2022', chunkSizeWarningLimit: 1500, assetsInlineLimit: 200000, rollupOptions: { output: { codeSplitting: false } } },
  test: { include: ['tests/unit/**/*.test.ts'], testTimeout: 60000 },
});
