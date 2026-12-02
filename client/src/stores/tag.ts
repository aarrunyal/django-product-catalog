import { ref } from 'vue'
import { defineStore } from 'pinia'

import { tagsList } from '@/api/endpoints'
import type { Tag } from '@/api/model'

export const useTagStore = defineStore('tag', () => {
  const tags = ref<Tag[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchTags() {
    loading.value = true
    error.value = null
    try {
      tags.value = await tagsList()
    } catch {
      error.value = 'Could not load tags.'
    } finally {
      loading.value = false
    }
  }

  return { tags, loading, error, fetchTags }
})
