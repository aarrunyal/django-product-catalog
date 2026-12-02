import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useDebounceFn } from '@vueuse/core'

import { productsList } from '@/api/endpoints'
import type { Product, ProductsListParams } from '@/api/model'

export interface ProductFilters {
  search: string
  categories: string[]
  tags: string[]
}

// Filter params not in the API schema yet (the backend ignores them for now).
// Delete this once the backend declares them and `pnpm api:generate` has run.
interface PendingProductFilterParams {
  search?: string
  categories?: string[]
  tags?: string[]
}

export const useProductStore = defineStore('product', () => {
  const products = ref<Product[]>([])
  const count = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const filters = ref<ProductFilters>({ search: '', categories: [], tags: [] })
  const page = ref(1)
  const pageSize = ref(12)

  // Incremented per request so a slower, older response can't overwrite a newer one.
  let requestId = 0

  const pageCount = computed(() => Math.max(1, Math.ceil(count.value / pageSize.value)))
  const hasActiveFilters = computed(
    () =>
      !!filters.value.search.trim() ||
      filters.value.categories.length > 0 ||
      filters.value.tags.length > 0,
  )

  async function fetchProducts() {
    const id = ++requestId
    const { search, categories, tags } = filters.value
    const params: ProductsListParams & PendingProductFilterParams = {
      page: page.value,
      page_size: pageSize.value,
      search: search.trim() || undefined,
      categories: categories.length ? categories : undefined,
      tags: tags.length ? tags : undefined,
    }

    loading.value = true
    error.value = null
    try {
      const response = await productsList(params)
      if (id !== requestId) return
      products.value = response.results
      count.value = response.count
    } catch {
      if (id === requestId) error.value = 'Could not load products.'
    } finally {
      if (id === requestId) loading.value = false
    }
  }

  // Filter changes wait for a pause (typing, picking several tags/categories) before fetching.
  const fetchProductsDebounced = useDebounceFn(fetchProducts, 300, { maxWait: 1000 })

  function applyFilters() {
    page.value = 1
    fetchProductsDebounced()
  }

  function setPage(next: number) {
    page.value = Math.min(Math.max(1, next), pageCount.value)
    fetchProducts()
  }

  function setSearch(search: string) {
    const changed = search.trim() !== filters.value.search.trim()
    filters.value.search = search
    if (changed) applyFilters()
  }

  function setCategories(categories: string[]) {
    filters.value.categories = categories
    applyFilters()
  }

  function toggleTag(slug: string) {
    const { tags } = filters.value
    filters.value.tags = tags.includes(slug) ? tags.filter((t) => t !== slug) : [...tags, slug]
    applyFilters()
  }

  function clearFilters() {
    filters.value = { search: '', categories: [], tags: [] }
    applyFilters()
  }

  return {
    filters,
    page,
    pageSize,
    products,
    count,
    pageCount,
    hasActiveFilters,
    loading,
    error,
    fetchProducts,
    setPage,
    setSearch,
    setCategories,
    toggleTag,
    clearFilters,
  }
})
