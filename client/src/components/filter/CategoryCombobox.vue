<script setup lang="ts">
import { computed } from 'vue'
import { CheckIcon, ChevronsUpDownIcon, XIcon } from '@lucide/vue'

import type { Category } from '@/api/model'
import { Badge } from '@/components/ui/badge'
import {
  Combobox,
  ComboboxAnchor,
  ComboboxEmpty,
  ComboboxInput,
  ComboboxItem,
  ComboboxItemIndicator,
  ComboboxList,
  ComboboxTrigger,
  ComboboxViewport,
} from '@/components/ui/combobox'

const props = defineProps<{
  categories: Category[]
  modelValue: string[]
  id?: string
  disabled?: boolean
}>()

const emit = defineEmits<{ 'update:modelValue': [slugs: string[]] }>()

const nameBySlug = computed(() => new Map(props.categories.map((c) => [c.slug, c.name])))

// Chips in the order the categories were picked.
const selectedCategories = computed(() =>
  props.modelValue.map((slug) => ({ slug, name: nameBySlug.value.get(slug) ?? slug })),
)

function onSelect(value: unknown) {
  const slugs = Array.isArray(value) ? value.filter((v): v is string => typeof v === 'string') : []
  emit('update:modelValue', slugs)
}

function remove(slug: string) {
  emit(
    'update:modelValue',
    props.modelValue.filter((s) => s !== slug),
  )
}
</script>

<template>
  <div class="flex flex-col gap-2">
    <Combobox
      :model-value="modelValue"
      :disabled="disabled"
      multiple
      open-on-click
      @update:model-value="onSelect"
    >
      <ComboboxAnchor class="relative w-full">
        <ComboboxInput :id="id" placeholder="Search categories…" class="pr-8" />
        <ComboboxTrigger
          class="absolute inset-y-0 right-0 flex items-center px-2 text-muted-foreground"
          aria-label="Show categories"
        >
          <ChevronsUpDownIcon />
        </ComboboxTrigger>
      </ComboboxAnchor>

      <ComboboxList>
        <ComboboxViewport>
          <ComboboxEmpty>No category found.</ComboboxEmpty>
          <ComboboxItem
            v-for="category in categories"
            :key="category.slug"
            :value="category.slug"
            :text-value="category.name"
          >
            {{ category.name }}
            <ComboboxItemIndicator>
              <CheckIcon />
            </ComboboxItemIndicator>
          </ComboboxItem>
        </ComboboxViewport>
      </ComboboxList>
    </Combobox>

    <ul
      v-if="selectedCategories.length"
      class="flex flex-wrap gap-1"
      aria-label="Selected categories"
    >
      <li v-for="category in selectedCategories" :key="category.slug">
        <Badge variant="secondary" class="pr-0.5">
          {{ category.name }}
          <button
            type="button"
            class="rounded-full p-0.5 hover:bg-foreground/10 focus-visible:outline-2 focus-visible:outline-ring"
            :aria-label="`Remove ${category.name}`"
            @click="remove(category.slug)"
          >
            <XIcon class="size-3" aria-hidden="true" />
          </button>
        </Badge>
      </li>
    </ul>
  </div>
</template>
