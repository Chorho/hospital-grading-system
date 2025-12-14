<template>
  <div class="admin-view">
    <!-- 顶部导航栏 -->
    <nav class="top-navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <h2>教学系统 - 管理员</h2>
        </div>
        <div class="nav-user">
          <!-- 用户下拉菜单 -->
          <div class="user-dropdown">
            <button class="user-trigger" @click="toggleDropdown">
              <span class="welcome-text">欢迎, {{ currentUser.full_name || currentUser.username }}</span>
              <span class="dropdown-arrow" :class="{ 'dropdown-arrow--open': dropdownOpen }">▼</span>
            </button>
            <transition name="dropdown">
              <div v-if="dropdownOpen" class="dropdown-menu">
                <button class="dropdown-item" @click="changePassword">
                  <span class="dropdown-icon">🔒</span>
                  修改密码
                </button>
                <button class="dropdown-item logout-item" @click="logout">
                  <span class="dropdown-icon">🚪</span>
                  退出登录
                </button>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </nav>
    
    <div class="main-container">
      <!-- 侧边菜单 -->
      <div class="sidebar">
        <div class="menu-section">
          <h3 class="menu-title">系统概览</h3>
          <router-link to="/admin/system-info" class="menu-item">
            <span class="menu-icon">🏠</span>
            <span class="menu-text">系统说明</span>
          </router-link>
          <router-link to="/admin/overview" class="menu-item">
            <span class="menu-icon">📈</span>
            <span class="menu-text">考核概览</span>
          </router-link>
        </div>

        <div class="menu-section">
          <h3 class="menu-title">考试功能</h3>
          <router-link 
            to="/admin/exam/test" 
            class="menu-item"
            :key="'admin-test'"
          >
            <span class="menu-icon">📝</span>
            <span class="menu-text">模拟测试</span>
          </router-link>
          <router-link 
            to="/admin/exam/training" 
            class="menu-item"
            :key="'admin-training'"
          >
            <span class="menu-icon">🎯</span>
            <span class="menu-text">培训考核</span>
          </router-link>
          <router-link to="/admin/results" class="menu-item">
            <span class="menu-icon">📊</span>
            <span class="menu-text">考试历史</span>
          </router-link>
        </div>

        <div class="menu-section">
          <h3 class="menu-title">系统管理</h3>
          <router-link to="/admin/questions" class="menu-item">
            <span class="menu-icon">📚</span>
            <span class="menu-text">题库管理</span>
          </router-link>
          <router-link to="/admin/users" class="menu-item">
            <span class="menu-icon">👥</span>
            <span class="menu-text">用户管理</span>
          </router-link>
        </div>
      </div>
      
      <!-- 主内容区域 -->
      <div class="content-area">
        <router-view></router-view>
      </div>
    </div>
    
    <!-- 修改密码模态框 -->
    <PasswordModal ref="passwordModal" />
  </div>
</template>

<script>
import api from '../services/api'
import PasswordModal from '../components/PasswordModal.vue'

export default {
  name: 'AdminView',
  components: {
    PasswordModal
  },
  data() {
    return {
      currentUser: {
        username: '',
        full_name: ''
      },
      dropdownOpen: false
    }
  },
  async mounted() {
    await this.loadCurrentUser()
    document.addEventListener('click', this.handleClickOutside)
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleClickOutside)
  },
  methods: {
    async loadCurrentUser() {
      try {
        const response = await api.get('/api/users/me')
        this.currentUser = response.data
      } catch (error) {
        console.error('加载用户信息时出错:', error)
      }
    },
    
    toggleDropdown(event) {
      event.stopPropagation()
      this.dropdownOpen = !this.dropdownOpen
    },
    
    handleClickOutside(event) {
      if (!event.target.closest('.user-dropdown')) {
        this.dropdownOpen = false
      }
    },
    
    changePassword() {
      this.dropdownOpen = false
      this.$refs.passwordModal.show()
    },
    
    logout() {
      this.dropdownOpen = false
      localStorage.removeItem('token')
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.admin-view {
  min-height: 100vh;
  background: #f8fafc;
}

/* 顶部导航栏 */
.top-navbar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1001;
}

.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 64px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nav-brand h2 {
  margin: 0;
  font-size: 1.4em;
  font-weight: 600;
}

.nav-user {
  display: flex;
  align-items: center;
}

/* 用户下拉菜单 - 修复部分 */
.user-dropdown {
  position: relative;
  display: inline-block;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.95em;
  font-family: inherit;
  outline: none;
  /* 重置可能被Bootstrap覆盖的样式 */
  margin: 0;
  line-height: normal;
  appearance: none;
  -webkit-appearance: none;
}

.user-trigger:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.5);
}

.welcome-text {
  font-weight: 500;
}

.dropdown-arrow {
  font-size: 0.8em;
  transition: transform 0.3s ease;
}

/* 修改：使用类名控制箭头旋转，而不是悬浮 */
.dropdown-arrow--open {
  transform: rotate(180deg);
}

/* 删除原来的悬浮效果 */
/* .user-dropdown:hover .dropdown-arrow {
  transform: rotate(180deg);
} */

/* 下拉菜单动画 */
.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.3s ease;
  transform-origin: top right;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: scale(0.95) translateY(-10px);
}

.dropdown-enter-to,
.dropdown-leave-from {
  opacity: 1;
  transform: scale(1) translateY(0);
}

/* 下拉菜单内容 - 关键修复 */
.dropdown-menu {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 8px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  border: 1px solid #e2e8f0;
  min-width: 160px;
  z-index: 1000;
  overflow: hidden;
  /* 确保显示 */
  display: block;
  visibility: visible;
  opacity: 1;
  /* 重置可能被覆盖的样式 */
  transform: none;
  clip: auto;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 12px 16px;
  background: none;
  border: none;
  color: #475569;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 0.9em;
  text-align: left;
  font-family: inherit;
  outline: none;
  /* 重置可能被Bootstrap覆盖的样式 */
  margin: 0;
  line-height: normal;
  appearance: none;
  -webkit-appearance: none;
}

.dropdown-item:hover {
  background: #f8fafc;
  color: #334155;
}

.dropdown-icon {
  font-size: 1.1em;
  width: 16px;
  text-align: center;
}

.logout-item {
  color: #ef4444;
  border-top: 1px solid #f1f5f9;
}

.logout-item:hover {
  background: #fef2f2;
  color: #dc2626;
}

/* 确保没有Bootstrap样式覆盖 */
.user-dropdown * {
  box-sizing: border-box;
}

/* 主容器 */
.main-container {
  display: flex;
  min-height: calc(100vh - 64px);
}

/* 侧边菜单 */
.sidebar {
  width: 280px;
  background: white;
  border-right: 1px solid #e2e8f0;
  padding: 24px 0;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
  position: sticky;
  top: 64px;
  height: calc(100vh - 64px);
  overflow-y: auto;
  overscroll-behavior: contain;
}

.menu-section {
  margin-bottom: 32px;
  padding: 0 20px;
}

.menu-title {
  font-size: 0.85em;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin: 0 0 16px 0;
  padding: 0 12px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  color: #475569;
  text-decoration: none;
  border-radius: 8px;
  margin-bottom: 4px;
  transition: all 0.3s ease;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  font-size: 0.95em;
}

.menu-item:hover {
  background: #f1f5f9;
  color: #334155;
}

.menu-item.router-link-active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.menu-icon {
  font-size: 1.1em;
  width: 20px;
  text-align: center;
}

.menu-text {
  font-weight: 500;
}

/* 内容区域 */
.content-area {
  flex: 1;
  padding: 32px;
  background: #f8fafc;
  overflow-y: auto;
  height: calc(100vh - 64px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .main-container {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid #e2e8f0;
    position: static;
    height: auto;
    overflow-y: visible;
  }
  
  .nav-container {
    padding: 0 16px;
  }
  
  .nav-brand h2 {
    font-size: 1.2em;
  }
  
  .content-area {
    padding: 20px;
    height: auto;
  }
  
  .welcome-text {
    display: none;
  }
  
  .user-trigger {
    padding: 8px 12px;
  }
  
  .dropdown-menu {
    right: -10px;
  }
}
</style>