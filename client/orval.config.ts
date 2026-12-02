import { defineConfig } from 'orval'

// Input is the temporary schema that scripts/generate-api.sh downloads from the
// running backend and deletes afterwards. Run `pnpm api:generate`, not `orval`.
export default defineConfig({
  catalog: {
    input: {
      target: './schema.json',
    },
    output: {
      client: 'axios-functions',
      mode: 'tags-split',
      target: 'src/api/endpoints',
      schemas: 'src/api/model',
      clean: true,
      override: {
        mutator: {
          path: 'src/services/AxiosService.ts',
          name: 'apiClient',
        },
      },
    },
  },
})
