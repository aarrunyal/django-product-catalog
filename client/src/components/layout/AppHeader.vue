<script setup lang="ts">
import { PackageIcon } from '@lucide/vue'
</script>

<template>
  <header class="sticky top-0 z-40 border-b bg-background/95 backdrop-blur">
    <div class="mx-auto flex h-14 max-w-7xl items-center gap-2 px-4 sm:px-6 lg:px-8">
      <PackageIcon class="size-5" aria-hidden="true" />
      <span class="font-semibold">Product Catalog</span>
    </div>
  </header>
</template>
