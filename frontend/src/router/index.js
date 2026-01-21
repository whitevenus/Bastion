import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import Home from '@/views/Home.vue'
import FlowList from '@/views/FlowList.vue'
import FlowDesigner from '@/views/FlowDesigner.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    redirect: '/home',
    children: [
      {
        path: 'home',
        name: 'Home',
        component: Home
      },
      {
        path: 'flows',
        name: 'FlowList',
        component: FlowList
      },
      {
        path: 'designer/:id',
        name: 'FlowDesigner',
        component: FlowDesigner
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫（预留扩展认证逻辑）
router.beforeEach((to, from, next) => {
  // 后续可在此添加认证逻辑
  next()
})

export default router

