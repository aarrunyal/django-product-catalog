import type { Category, Tag } from '@/api/model'

export interface TagFilterProps {
  tags: Tag[]
  selected: string[]
  loading?: boolean
  error?: string | null
}

export interface TagFilterEmits {
  toggle: [slug: string]
}

export interface CategoryComboboxProps {
  categories: Category[]
  modelValue: string[]
  id?: string
  disabled?: boolean
}

export interface CategoryComboboxEmits {
  'update:modelValue': [slugs: string[]]
}

export interface ProductSearchInputProps {
  id?: string
}
