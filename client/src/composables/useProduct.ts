import { computed, toValue, type MaybeRefOrGetter } from 'vue'

import type { Product } from '@/api/model'

// The API sends prices without a currency; the catalog shows them in USD.
const priceFormatter = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const dateFormatter = new Intl.DateTimeFormat('en-US', { dateStyle: 'medium' })

/** Display-ready values for a product: price, stock line, status and dates. */
export function useProduct(source: MaybeRefOrGetter<Product>) {
  const product = computed(() => toValue(source))

  const price = computed(() => priceFormatter.format(Number(product.value.price)))
  const inStock = computed(() => product.value.stock_quantity > 0)
  const stockLabel = computed(() =>
    inStock.value ? `${product.value.stock_quantity} in stock` : 'Out of stock',
  )
  const stockClass = computed(() =>
    inStock.value ? 'text-emerald-600 dark:text-emerald-400' : 'text-destructive',
  )
  const isActive = computed(() => product.value.status === 'active')
  const createdAt = computed(() => dateFormatter.format(new Date(product.value.created_at)))
  const updatedAt = computed(() => dateFormatter.format(new Date(product.value.updated_at)))

  return { price, inStock, stockLabel, stockClass, isActive, createdAt, updatedAt }
}
