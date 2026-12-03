import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useDebounceFn } from '@vueuse/core'
import { isAxiosError } from 'axios'

import { productsList, productsRetrieve } from '@/api/endpoints'
import type { Product } from '@/api/model'
import type { ProductFilters } from '@/types/product'

const emptyFilters = (): ProductFilters => ({ search: '', categories: [], tags: [] })

export const useProductStore = defineStore('product', () => {
  const products = ref<Product[]>([])
  const product = ref<Product | null>(null)
  const count = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const filters = ref(emptyFilters())
  const page = ref(1)
  const pageSize = ref(12)

  const pageCount = computed(() => Math.max(1, Math.ceil(count.value / pageSize.value)))
  const hasActiveFilters = computed(
    () =>
      !!filters.value.search.trim() ||
      filters.value.categories.length > 0 ||
      filters.value.tags.length > 0,
  )

  async function all() {
    const { search, categories, tags } = filters.value
    loading.value = true
    error.value = null
    try {
      const response = await productsList({
        page: page.value,
        page_size: pageSize.value,
        search: search.trim() || undefined,
        categories: categories.length ? categories : undefined,
        tags: tags.length ? tags : undefined,
      })
      products.value = response.results
      count.value = response.count
    } catch {
      error.value = 'Could not load products.'
    } finally {
      loading.value = false
    }
  }

  async function get(slug: string) {
    // Show what the list already knows about this product while the full copy loads.
    product.value = products.value.find((p) => p.slug === slug) ?? null
    loading.value = true
    error.value = null
    try {
      product.value = await productsRetrieve(slug)
    } catch (e) {
      error.value =
        isAxiosError(e) && e.response?.status === 404
          ? 'Product not found.'
          : 'Could not load this product.'
    } finally {
      loading.value = false
    }
  }

  // Filter changes wait for a pause (typing, picking several tags/categories),
  // then go back to page 1 and fetch.
  const applyFilters = useDebounceFn(
    () => {
      page.value = 1
      all()
    },
    300,
    { maxWait: 1000 },
  )

  function setPage(next: number) {
    page.value = Math.min(Math.max(1, next), pageCount.value)
    all()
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
    filters.value = emptyFilters()
    applyFilters()
  }

  return {
    products,
    product,
    count,
    loading,
    error,
    filters,
    page,
    pageSize,
    pageCount,
    hasActiveFilters,
    all,
    get,
    setPage,
    setSearch,
    setCategories,
    toggleTag,
    clearFilters,
  }
})
