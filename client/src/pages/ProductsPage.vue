<script setup lang="ts">
import TwoColumnLayout from '@/components/layout/TwoColumnLayout.vue'
import ProductFilters from '@/components/filter/ProductFilters.vue'
import ProductCatalog from '@/components/product/ProductCatalog.vue'
</script>

<template>
  <TwoColumnLayout>
    <template #main>
      <ProductCatalog />
    </template>
    <template #aside>
      <ProductFilters />
    </template>
  </TwoColumnLayout>
</template>
