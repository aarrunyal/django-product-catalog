<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { storeToRefs } from 'pinia'

import { Button } from '@/components/ui/button'
import { Card, CardAction, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Separator } from '@/components/ui/separator'
import { useCategoryStore } from '@/stores/category'
import { useProductStore } from '@/stores/product'
import { useTagStore } from '@/stores/tag'
import CategoryCombobox from './CategoryCombobox.vue'
import ProductSearchInput from './ProductSearchInput.vue'
import TagFilter from './TagFilter.vue'

const productStore = useProductStore()
const tagStore = useTagStore()
const categoryStore = useCategoryStore()

const { filters, hasActiveFilters } = storeToRefs(productStore)
const { tags, loading: tagsLoading, error: tagsError } = storeToRefs(tagStore)
const {
  categories,
  loading: categoriesLoading,
  error: categoriesError,
} = storeToRefs(categoryStore)

// Bound straight to the store; the store debounces the request.
const search = computed({
  get: () => filters.value.search,
  set: (value: string) => productStore.setSearch(value),
})

onMounted(() => {
  tagStore.fetchTags()
  categoryStore.fetchCategories()
})
</script>

<template>
  <Card>
    <CardHeader>
      <CardTitle>Filters</CardTitle>
      <CardAction v-if="hasActiveFilters">
        <Button variant="ghost" size="xs" @click="productStore.clearFilters()">Clear all</Button>
      </CardAction>
    </CardHeader>

    <CardContent class="flex flex-col gap-5">
      <section class="flex flex-col gap-2" aria-labelledby="filter-tags-heading">
        <h3 id="filter-tags-heading" class="text-sm font-medium">Tags</h3>
        <TagFilter
          :tags="tags"
          :selected="filters.tags"
          :loading="tagsLoading"
          :error="tagsError"
          @toggle="productStore.toggleTag"
        />
      </section>

      <Separator />

      <section class="flex flex-col gap-2">
        <Label for="filter-product-search">Search products</Label>
        <ProductSearchInput id="filter-product-search" v-model="search" />
      </section>

      <Separator />

      <section class="flex flex-col gap-2">
        <Label for="filter-category">Categories</Label>
        <CategoryCombobox
          id="filter-category"
          :categories="categories"
          :model-value="filters.categories"
          :disabled="categoriesLoading"
          @update:model-value="productStore.setCategories"
        />
        <p v-if="categoriesError" class="text-xs text-destructive">{{ categoriesError }}</p>
      </section>
    </CardContent>
  </Card>
</template>
