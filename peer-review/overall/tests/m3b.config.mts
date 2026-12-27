import { resolve } from 'node:path'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  resolve: { alias: { '@shared': resolve(import.meta.dirname, 'app/shared') } },
  test: {
    environment: 'node',
    include: ['m3b/sc6.test.ts'],
  },
})
