<script setup lang="ts">
import { ImageIcon } from '@lucide/vue'

import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { useProduct } from '@/composables/useProduct'
import type { ProductProps } from '@/types/product'

const props = defineProps<ProductProps>()

const { price, stockLabel, stockClass, createdAt, updatedAt } = useProduct(() => props.product)
</script>

<template>
  <article class="grid grid-cols-1 gap-8 lg:grid-cols-2">
    <!-- Placeholder until products have images. -->
    <div
      class="flex aspect-4/3 items-center justify-center rounded-xl bg-muted text-muted-foreground"
    >
      <ImageIcon class="size-16 opacity-40" aria-hidden="true" />
    </div>

    <div class="flex flex-col gap-5">
      <header class="flex flex-col gap-1">
        <div class="flex items-start justify-between gap-3">
          <h1 class="text-2xl font-semibold">{{ product.name }}</h1>
          <Badge v-if="product.is_featured" class="shrink-0">Featured</Badge>
        </div>
        <p class="font-mono text-xs text-muted-foreground">SKU {{ product.sku }}</p>
      </header>

      <div class="flex items-baseline gap-3">
        <span class="text-3xl font-semibold">{{ price }}</span>
        <span class="text-sm font-medium" :class="stockClass">{{ stockLabel }}</span>
      </div>

      <p v-if="product.description" class="whitespace-pre-line text-muted-foreground">
        {{ product.description }}
      </p>

      <Separator />

      <dl class="grid grid-cols-[auto_1fr] items-start gap-x-6 gap-y-3 text-sm">
        <dt class="text-muted-foreground">Categories</dt>
        <dd class="flex flex-wrap gap-1">
          <Badge v-for="category in product.categories" :key="category.slug" variant="secondary">
            {{ category.name }}
          </Badge>
          <span v-if="!product.categories.length">—</span>
        </dd>

        <dt class="text-muted-foreground">Tags</dt>
        <dd class="flex flex-wrap gap-1">
          <Badge v-for="tag in product.tags" :key="tag.slug" variant="outline">
            #{{ tag.name }}
          </Badge>
          <span v-if="!product.tags.length">—</span>
        </dd>

        <dt class="text-muted-foreground">Added</dt>
        <dd>{{ createdAt }}</dd>

        <dt class="text-muted-foreground">Updated</dt>
        <dd>{{ updatedAt }}</dd>
      </dl>
    </div>
  </article>
</template>
