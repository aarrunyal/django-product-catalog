<script setup lang="ts">
// 8-column grid: #main spans 6/8 on the left, #aside 2/8 on the right.
// Below lg the columns stack and the aside moves above the main content.
</script>

<template>
  <div class="grid grid-cols-1 gap-6 lg:grid-cols-8">
    <section class="min-w-0 lg:col-span-6">
      <slot name="main" />
    </section>
    <aside class="order-first lg:order-none lg:col-span-2">
      <div class="lg:sticky lg:top-20">
        <slot name="aside" />
      </div>
    </aside>
  </div>
</template>
