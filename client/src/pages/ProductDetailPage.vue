<script setup lang="ts">
import ProductDetail from '@/components/product/ProductDetail.vue'
import type { ProductSlugProps } from '@/types/product'

defineProps<ProductSlugProps>()
</script>

<template>
  <ProductDetail :slug="slug" />
</template>
