<script setup lang="ts">
import type { Tag } from '@/api/model'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

defineProps<{
  tags: Tag[]
  selected: string[]
  loading?: boolean
  error?: string | null
}>()

const emit = defineEmits<{ toggle: [slug: string] }>()
</script>

<template>
  <div v-if="loading" class="flex flex-wrap gap-1.5">
    <Skeleton v-for="n in 8" :key="n" class="h-7 w-16 rounded-full" />
  </div>
  <p v-else-if="error" class="text-xs text-destructive">{{ error }}</p>
  <p v-else-if="tags.length === 0" class="text-xs text-muted-foreground">No tags yet.</p>
  <div v-else class="flex flex-wrap gap-1.5" role="group" aria-label="Filter by tag">
    <Button
      v-for="tag in tags"
      :key="tag.slug"
      :variant="selected.includes(tag.slug) ? 'default' : 'outline'"
      :aria-pressed="selected.includes(tag.slug)"
      size="sm"
      class="rounded-full"
      @click="emit('toggle', tag.slug)"
    >
      {{ tag.name }}
    </Button>
  </div>
</template>
