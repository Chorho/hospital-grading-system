import { createRouter, createWebHistory } from 'vue-router'
import Login from './components/Login.vue'
import SystemInfo from './components/SystemInfo.vue'
import Exam from './components/Exam.vue'
import Results from './components/Results.vue'
import AdminView from './views/AdminView.vue'
import UserView from './views/UserView.vue'
import api from './services/api'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login },
  { 
    path: '/admin', 
    component: AdminView,
    meta: { requiresAdmin: true }, // 添加管理员权限要求
    children: [
      { path: 'system-info', component: SystemInfo },
      { path: 'overview', component: () => import('./components/Overview.vue') },
      { 
        path: 'exam/:type', 
        component: Exam,
        props: true
      },
      { path: 'results', component: Results },
      { path: 'questions', component: () => import('./components/QuestionManagement.vue') },
      { path: 'users', component: () => import('./components/UserManagement.vue') }
    ]
  },
  { 
    path: '/user', 
    component: UserView,
    meta: { requiresUser: true }, // 添加普通用户权限要求
    children: [
      { path: 'system-info', component: SystemInfo },
      { 
        path: 'exam/:type', 
        component: Exam,
        props: true
      },
      { path: 'results', component: Results }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 获取当前用户信息的函数
const getCurrentUser = async () => {
  try {
    const token = localStorage.getItem('token')
    if (!token) return null
    
    const response = await api.get('/api/users/me')
    return response.data
  } catch (error) {
    console.error('获取用户信息失败:', error)
    localStorage.removeItem('token')
    return null
  }
}

// 增强的路由守卫
router.beforeEach(async (to, from, next) => {
  const token = localStorage.getItem('token')
  
  console.log('🔐 路由守卫检查:')
  console.log('目标路径:', to.path)
  console.log('是否有token:', !!token)
  
  // 如果没有token且不是访问登录页，重定向到登录页
  if (!token && to.path !== '/login') {
    console.log('未登录，重定向到登录页')
    next('/login')
    return
  }
  
  // 如果有token
  if (token) {
    try {
      const currentUser = await getCurrentUser()
      console.log('当前用户:', currentUser)
      
      if (!currentUser) {
        console.log('用户信息获取失败，清除token并重定向')
        localStorage.removeItem('token')
        next('/login')
        return
      }
      
      // 检查管理员权限
      if (to.meta.requiresAdmin && !currentUser.is_admin) {
        console.log('权限不足: 普通用户尝试访问管理员页面')
        alert('权限不足，您不是管理员')
        next('/user/system-info') // 重定向到用户首页
        return
      }
      
      // 检查用户权限（防止管理员访问用户页面？根据需求决定）
      if (to.meta.requiresUser && currentUser.is_admin) {
        console.log('管理员访问用户页面，允许但可以提示')
        // 管理员可以访问用户页面，不阻止
      }
      
      // 如果已登录但访问登录页，重定向到对应首页
      if (to.path === '/login') {
        const redirectPath = currentUser.is_admin ? '/admin/system-info' : '/user/system-info'
        console.log('已登录，重定向到:', redirectPath)
        next(redirectPath)
        return
      }
      
    } catch (error) {
      console.error('路由守卫出错:', error)
      localStorage.removeItem('token')
      next('/login')
      return
    }
  }
  
  next()
})

// 检查是否有进行中的考试
const checkActiveExam = async () => {
  try {
    const token = localStorage.getItem('token')
    if (!token) return null
    
    const response = await fetch('http://localhost:2024/api/exams/sessions', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      const sessions = await response.json()
      const activeExam = sessions.find(session => session.status === 'in_progress')
      return activeExam
    }
    return null
  } catch (error) {
    console.error('检查考试状态时出错:', error)
    return null
  }
}

export default router