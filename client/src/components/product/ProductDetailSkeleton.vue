<script setup lang="ts">
import { Separator } from '@/components/ui/separator'
import { Skeleton } from '@/components/ui/skeleton'
</script>

<template>
  <div class="grid grid-cols-1 gap-8 lg:grid-cols-2" aria-busy="true" aria-label="Loading product">
    <Skeleton class="aspect-4/3 w-full rounded-xl" />

    <div class="flex flex-col gap-5">
      <div class="flex flex-col gap-2">
        <Skeleton class="h-8 w-3/4" />
        <Skeleton class="h-3 w-1/4" />
      </div>
      <Skeleton class="h-9 w-1/3" />
      <div class="flex flex-col gap-2">
        <Skeleton class="h-4 w-full" />
        <Skeleton class="h-4 w-full" />
        <Skeleton class="h-4 w-2/3" />
      </div>
      <Separator />
      <div class="flex flex-col gap-3">
        <Skeleton class="h-5 w-1/2" />
        <Skeleton class="h-5 w-2/5" />
        <Skeleton class="h-4 w-1/3" />
      </div>
    </div>
  </div>
</template>
