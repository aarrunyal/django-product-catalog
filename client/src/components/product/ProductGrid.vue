<script setup lang="ts">
import type { ProductGridProps } from '@/types/product'
import ProductCard from './ProductCard.vue'

defineProps<ProductGridProps>()
</script>

<template>
  <ul class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
    <li v-for="product in products" :key="product.slug">
      <RouterLink
        :to="{ name: 'product-detail', params: { slug: product.slug } }"
        class="block h-full rounded-xl outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
      >
        <ProductCard :product="product" class="h-full transition-shadow hover:shadow-md" />
      </RouterLink>
    </li>
  </ul>
</template>
