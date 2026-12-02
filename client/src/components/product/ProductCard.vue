<script setup lang="ts">
import { computed } from 'vue'
import { ImageIcon } from '@lucide/vue'

import type { Product } from '@/api/model'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

const props = defineProps<{ product: Product }>()

// The API sends prices without a currency; the catalog shows them in USD.
const priceFormatter = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

const price = computed(() => priceFormatter.format(Number(props.product.price)))
const inStock = computed(() => props.product.stock_quantity > 0)
const isActive = computed(() => props.product.status === 'active')
</script>

<template>
  <Card class="pt-0">
    <!-- Placeholder until products have images. -->
    <div class="flex aspect-4/3 items-center justify-center bg-muted text-muted-foreground">
      <ImageIcon class="size-10 opacity-40" aria-hidden="true" />
    </div>

    <CardHeader>
      <div class="flex items-start justify-between gap-2">
        <CardTitle class="line-clamp-2">{{ product.name }}</CardTitle>
        <Badge v-if="product.is_featured" class="shrink-0">Featured</Badge>
      </div>
      <CardDescription class="font-mono text-xs">{{ product.sku }}</CardDescription>
    </CardHeader>

    <CardContent class="flex flex-1 flex-col gap-3">
      <p v-if="product.description" class="line-clamp-2 text-muted-foreground">
        {{ product.description }}
      </p>

      <div class="mt-auto flex items-baseline justify-between gap-2">
        <span class="text-lg font-semibold">{{ price }}</span>
        <span
          class="text-xs font-medium"
          :class="inStock ? 'text-emerald-600 dark:text-emerald-400' : 'text-destructive'"
        >
          {{ inStock ? `${product.stock_quantity} in stock` : 'Out of stock' }}
        </span>
      </div>

      <div v-if="product.categories.length" class="flex flex-wrap gap-1">
        <Badge v-for="category in product.categories" :key="category.slug" variant="secondary">
          {{ category.name }}
        </Badge>
      </div>

      <div v-if="product.tags.length" class="flex flex-wrap gap-1">
        <Badge v-for="tag in product.tags" :key="tag.slug" variant="outline">
          #{{ tag.name }}
        </Badge>
      </div>

      <div class="flex items-center gap-1.5 text-xs text-muted-foreground">
        <span
          class="size-2 rounded-full"
          :class="isActive ? 'bg-emerald-500' : 'bg-muted-foreground/40'"
          aria-hidden="true"
        />
        {{ isActive ? 'Active' : 'Draft' }}
      </div>
    </CardContent>
  </Card>
</template>
