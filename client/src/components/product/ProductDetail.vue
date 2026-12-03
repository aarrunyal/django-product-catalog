<script setup lang="ts">
import { watch } from 'vue'
import { storeToRefs } from 'pinia'
import { ArrowLeftIcon } from '@lucide/vue'

import { Button } from '@/components/ui/button'
import { useProductStore } from '@/stores/product'
import type { ProductSlugProps } from '@/types/product'
import ProductDetailInfo from './ProductDetailInfo.vue'
import ProductDetailSkeleton from './ProductDetailSkeleton.vue'

const props = defineProps<ProductSlugProps>()

const productStore = useProductStore()
const { product, loading, error } = storeToRefs(productStore)

// Refetch when the slug changes, e.g. going from one product straight to another.
watch(
  () => props.slug,
  (slug) => productStore.get(slug),
  { immediate: true },
)
</script>

<template>
  <div class="flex flex-col gap-6">
    <Button variant="ghost" size="sm" as-child class="self-start">
      <RouterLink :to="{ name: 'products' }">
        <ArrowLeftIcon aria-hidden="true" />
        All products
      </RouterLink>
    </Button>

    <div
      v-if="error"
      class="rounded-xl border border-destructive/30 bg-destructive/5 p-6 text-center"
      role="alert"
    >
      <p class="text-sm text-destructive">{{ error }}</p>
      <Button variant="outline" size="sm" class="mt-3" @click="productStore.get(slug)">
        Try again
      </Button>
    </div>

    <ProductDetailInfo v-else-if="product" :product="product" />

    <ProductDetailSkeleton v-else-if="loading" />
  </div>
</template>
