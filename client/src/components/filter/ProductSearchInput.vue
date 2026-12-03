<script setup lang="ts">
import { SearchIcon, XIcon } from '@lucide/vue'

import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton,
  InputGroupInput,
} from '@/components/ui/input-group'
import type { ProductSearchInputProps } from '@/types/filter'

defineProps<ProductSearchInputProps>()

// Presentational: the product store debounces the request.
const model = defineModel<string>({ required: true })
</script>

<template>
  <InputGroup>
    <InputGroupAddon>
      <SearchIcon aria-hidden="true" />
    </InputGroupAddon>
    <InputGroupInput
      :id="id"
      v-model="model"
      type="text"
      placeholder="Product name…"
      autocomplete="off"
    />
    <InputGroupAddon v-if="model" align="inline-end">
      <InputGroupButton size="icon-xs" aria-label="Clear search" @click="model = ''">
        <XIcon />
      </InputGroupButton>
    </InputGroupAddon>
  </InputGroup>
</template>
