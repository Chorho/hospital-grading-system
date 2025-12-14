<template>
  <div id="app">
    <router-view></router-view>
  </div>
</template>

<script>
// 在 App.vue 中添加
export default {
  name: 'App',
  data() {
    return {
      currentUser: null
    }
  },
  async created() {
    await this.loadCurrentUser()
  },
  methods: {
    async loadCurrentUser() {
      try {
        const token = localStorage.getItem('token')
        if (token) {
          const response = await api.get('/api/users/me')
          this.currentUser = response.data
        }
      } catch (error) {
        console.error('加载用户信息失败:', error)
        localStorage.removeItem('token')
      }
    }
  }
}
</script>