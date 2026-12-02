<script setup lang="ts">
import type { Product } from '@/api/model'
import ProductCard from './ProductCard.vue'

defineProps<{ products: Product[] }>()
</script>

<template>
  <ul class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
    <li v-for="product in products" :key="product.slug">
      <ProductCard :product="product" class="h-full" />
    </li>
  </ul>
</template>
