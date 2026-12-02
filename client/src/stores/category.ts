import { ref } from 'vue'
import { defineStore } from 'pinia'

import { categoriesList } from '@/api/endpoints'
import type { Category } from '@/api/model'

export const useCategoryStore = defineStore('category', () => {
  const categories = ref<Category[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchCategories() {
    loading.value = true
    error.value = null
    try {
      categories.value = await categoriesList()
    } catch {
      error.value = 'Could not load categories.'
    } finally {
      loading.value = false
    }
  }

  return { categories, loading, error, fetchCategories }
})
