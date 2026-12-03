import type { Product } from '@/api/model'

/** Product list filters held by the product store. */
export interface ProductFilters {
  search: string
  categories: string[]
  tags: string[]
}

/** One product: ProductCard, ProductDetailInfo. */
export interface ProductProps {
  product: Product
}

/** Slug from the `/products/:slug` route: ProductDetailPage, ProductDetail. */
export interface ProductSlugProps {
  slug: string
}

export interface ProductGridProps {
  products: Product[]
}

export interface ProductGridSkeletonProps {
  count?: number
}

export interface ProductPaginationProps {
  page: number
  pageSize: number
  total: number
}

export interface ProductPaginationEmits {
  'update:page': [page: number]
}
