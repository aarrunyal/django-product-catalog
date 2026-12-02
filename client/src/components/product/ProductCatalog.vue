<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { storeToRefs } from 'pinia'

import { Button } from '@/components/ui/button'
import { useProductStore } from '@/stores/product'
import ProductGrid from './ProductGrid.vue'
import ProductGridSkeleton from './ProductGridSkeleton.vue'
import ProductPagination from './ProductPagination.vue'

const productStore = useProductStore()
const { products, count, page, pageSize, loading, error, hasActiveFilters } =
  storeToRefs(productStore)

const rangeStart = computed(() => (count.value === 0 ? 0 : (page.value - 1) * pageSize.value + 1))
const rangeEnd = computed(() => Math.min(page.value * pageSize.value, count.value))

function changePage(next: number) {
  productStore.setPage(next)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => productStore.fetchProducts())
</script>

<template>
  <div class="flex flex-col gap-4">
    <div class="flex flex-wrap items-baseline justify-between gap-2">
      <h1 class="text-xl font-semibold">Products</h1>
      <p v-if="!loading && !error && count > 0" class="text-sm text-muted-foreground">
        Showing {{ rangeStart }}–{{ rangeEnd }} of {{ count }}
      </p>
    </div>

    <ProductGridSkeleton v-if="loading" :count="pageSize" />

    <div
      v-else-if="error"
      class="rounded-xl border border-destructive/30 bg-destructive/5 p-6 text-center"
      role="alert"
    >
      <p class="text-sm text-destructive">{{ error }}</p>
      <Button variant="outline" size="sm" class="mt-3" @click="productStore.fetchProducts()">
        Try again
      </Button>
    </div>

    <div v-else-if="count === 0" class="rounded-xl border border-dashed p-10 text-center">
      <template v-if="hasActiveFilters">
        <p class="font-medium">No products match these filters</p>
        <p class="mt-1 text-sm text-muted-foreground">Try a different search, category or tag.</p>
        <Button variant="outline" size="sm" class="mt-4" @click="productStore.clearFilters()">
          Clear filters
        </Button>
      </template>
      <p v-else class="font-medium">No products yet</p>
    </div>

    <template v-else>
      <ProductGrid :products="products" />
      <ProductPagination
        :page="page"
        :page-size="pageSize"
        :total="count"
        class="pt-2"
        @update:page="changePage"
      />
    </template>
  </div>
</template>
