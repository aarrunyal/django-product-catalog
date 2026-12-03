import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'products',
      component: () => import('@/pages/ProductsPage.vue'),
    },
    {
      path: '/products/:slug',
      name: 'product-detail',
      component: () => import('@/pages/ProductDetailPage.vue'),
      props: true,
    },
  ],
  scrollBehavior: (_to, _from, savedPosition) => savedPosition ?? { top: 0 },
})

export default router
