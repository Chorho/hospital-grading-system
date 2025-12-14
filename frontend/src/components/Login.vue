<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-card">
        <div class="login-header">
          <h3>医院等级评审进修考核系统</h3>
        </div>
        <div class="login-body">
          <form @submit.prevent="login">
            <div class="form-group">
              <label for="username" class="form-label">用户名</label>
              <input 
                type="text" 
                class="form-input" 
                id="username" 
                v-model="credentials.username" 
                placeholder="请输入用户名"
                required
              >
            </div>
            <div class="form-group">
              <label for="password" class="form-label">密码</label>
              <input 
                type="password" 
                class="form-input" 
                id="password" 
                v-model="credentials.password" 
                placeholder="请输入密码"
                required
              >
            </div>
            <div class="error-message" v-if="error">{{ error }}</div>
            <button type="submit" class="login-btn" :disabled="loading">
              {{ loading ? '登录中...' : '登录' }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../services/api'

export default {
  name: 'Login',
  data() {
    return {
      credentials: {
        username: '',
        password: ''
      },
      loading: false,
      error: ''
    }
  },
  methods: {
    async login() {
    this.loading = true
    this.error = ''
    
    try {
        const formData = new FormData()
        formData.append('username', this.credentials.username)
        formData.append('password', this.credentials.password)
        
        // 修改为正确的API路径
        const response = await api.post('/api/auth/token', formData)
        const token = response.data.access_token
        localStorage.setItem('token', token)
        
        const userResponse = await api.get('/api/users/me')
        const user = userResponse.data
        
        if (user.is_admin) {
        this.$router.push('/admin/system-info')
        } else {
        this.$router.push('/user/system-info')
        }
    } catch (error) {
        this.error = '用户名或密码错误'
    } finally {
        this.loading = false
    }
    },
    async handleLogin() {
  try {
    const response = await api.post('/api/auth/token', this.loginForm)
    const token = response.data.access_token
    localStorage.setItem('token', token)
    
    // 获取用户信息
    const userResponse = await api.get('/api/users/me')
    const user = userResponse.data
    
    console.log('登录成功，用户信息:', user)
    
    // 根据用户权限跳转到对应页面
    if (user.is_admin) {
      this.$router.push('/admin/system-info')
    } else {
      this.$router.push('/user/system-info')
    }
    
  } catch (error) {
    console.error('登录失败:', error)
    this.errorMessage = '用户名或密码错误'
  }
}
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 15%;
}

.login-box {
  width: 100%;
  max-width: 380px;
}

.login-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.login-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 30px 20px;
  text-align: center;
}

.login-header h3 {
  color: white;
  margin: 0;
  font-size: 1.4em;
  font-weight: 600;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.login-body {
  padding: 40px 30px 30px;
}

.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  color: #4a5568;
  font-weight: 500;
  font-size: 0.95em;
}

.form-input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s ease;
  background: #f8fafc;
}

.form-input:focus {
  outline: none;
  border-color: #667eea;
  background: white;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-input::placeholder {
  color: #a0aec0;
}

.error-message {
  background: #fed7d7;
  color: #c53030;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 14px;
  text-align: center;
  border: 1px solid #feb2b2;
}

.login-btn {
  width: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 14px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

.login-btn:active:not(:disabled) {
  transform: translateY(0);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-container {
    justify-content: center;
    padding-right: 0;
    padding: 20px;
  }
  
  .login-box {
    max-width: 100%;
  }
  
  .login-body {
    padding: 30px 20px 20px;
  }
}
</style>