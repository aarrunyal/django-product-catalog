<script setup lang="ts">
import {
  Pagination,
  PaginationContent,
  PaginationEllipsis,
  PaginationFirst,
  PaginationItem,
  PaginationLast,
  PaginationNext,
  PaginationPrevious,
} from '@/components/ui/pagination'
import type { ProductPaginationEmits, ProductPaginationProps } from '@/types/product'

defineProps<ProductPaginationProps>()
const emit = defineEmits<ProductPaginationEmits>()
</script>

<template>
  <Pagination
    v-if="total > pageSize"
    v-slot="{ page: currentPage }"
    :page="page"
    :items-per-page="pageSize"
    :total="total"
    :sibling-count="1"
    show-edges
    @update:page="emit('update:page', $event)"
  >
    <PaginationContent v-slot="{ items }">
      <PaginationFirst />
      <PaginationPrevious />
      <template v-for="(item, index) in items" :key="index">
        <PaginationItem
          v-if="item.type === 'page'"
          :value="item.value"
          :is-active="item.value === currentPage"
        >
          {{ item.value }}
        </PaginationItem>
        <PaginationEllipsis v-else :index="index" />
      </template>
      <PaginationNext />
      <PaginationLast />
    </PaginationContent>
  </Pagination>
</template>
