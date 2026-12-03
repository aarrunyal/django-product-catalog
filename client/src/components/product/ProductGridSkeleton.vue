<script setup lang="ts">
import { Card, CardContent, CardHeader } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import type { ProductGridSkeletonProps } from '@/types/product'

withDefaults(defineProps<ProductGridSkeletonProps>(), { count: 6 })
</script>

<template>
  <ul
    class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3"
    aria-busy="true"
    aria-label="Loading products"
  >
    <li v-for="n in count" :key="n">
      <Card class="pt-0">
        <Skeleton class="aspect-4/3 w-full rounded-none" />
        <CardHeader class="gap-2">
          <Skeleton class="h-5 w-3/4" />
          <Skeleton class="h-3 w-1/3" />
        </CardHeader>
        <CardContent class="flex flex-col gap-3">
          <Skeleton class="h-4 w-full" />
          <Skeleton class="h-6 w-1/4" />
          <div class="flex gap-1">
            <Skeleton class="h-5 w-20 rounded-full" />
            <Skeleton class="h-5 w-14 rounded-full" />
          </div>
        </CardContent>
      </Card>
    </li>
  </ul>
</template>
