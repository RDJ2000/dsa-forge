import { createRouter, createWebHistory } from 'vue-router'
import LandingView from './views/LandingView.vue'
import HomeView from './views/HomeView.vue'
import PatternView from './views/PatternView.vue'

export default createRouter({
  history: createWebHistory(),
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'landing', component: LandingView },
    { path: '/patterns', name: 'patterns', component: HomeView },
    { path: '/pattern/:slug', name: 'pattern', component: PatternView, props: true },
  ],
})
