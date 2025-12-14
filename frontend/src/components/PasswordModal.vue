<template>
  <div class="modal fade" id="passwordModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">修改密码</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submitChangePassword">
            <div class="mb-3">
              <label for="currentPassword" class="form-label">当前密码</label>
              <input 
                type="password" 
                class="form-control" 
                id="currentPassword" 
                v-model="passwordForm.currentPassword" 
                required
                placeholder="请输入当前密码"
              >
            </div>
            <div class="mb-3">
              <label for="newPassword" class="form-label">新密码</label>
              <input 
                type="password" 
                class="form-control" 
                id="newPassword" 
                v-model="passwordForm.newPassword" 
                required
                placeholder="请输入新密码"
                minlength="6"
              >
              <div class="form-text">密码长度至少6位</div>
            </div>
            <div class="mb-3">
              <label for="confirmPassword" class="form-label">确认新密码</label>
              <input 
                type="password" 
                class="form-control" 
                id="confirmPassword" 
                v-model="passwordForm.confirmPassword" 
                required
                placeholder="请再次输入新密码"
              >
            </div>
            <div v-if="errorMessage" class="alert alert-danger">
              {{ errorMessage }}
            </div>
            <div v-if="successMessage" class="alert alert-success">
              {{ successMessage }}
            </div>
            <div class="text-end">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                {{ loading ? '修改中...' : '确认修改' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap'
import api from '../services/api'

export default {
  name: 'PasswordModal',
  data() {
    return {
      passwordForm: {
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      },
      loading: false,
      errorMessage: '',
      successMessage: '',
      modal: null
    }
  },
  mounted() {
    this.modal = new Modal(document.getElementById('passwordModal'))
  },
  methods: {
    show() {
      this.resetForm()
      this.modal.show()
    },
    
    hide() {
      this.modal.hide()
    },
    
    resetForm() {
      this.passwordForm = {
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      }
      this.errorMessage = ''
      this.successMessage = ''
      this.loading = false
    },
    
    validateForm() {
      if (this.passwordForm.newPassword.length < 6) {
        this.errorMessage = '新密码长度至少6位'
        return false
      }
      
      if (this.passwordForm.newPassword !== this.passwordForm.confirmPassword) {
        this.errorMessage = '两次输入的新密码不一致'
        return false
      }
      
      if (this.passwordForm.currentPassword === this.passwordForm.newPassword) {
        this.errorMessage = '新密码不能与当前密码相同'
        return false
      }
      
      return true
    },
    
    async submitChangePassword() {
      this.errorMessage = ''
      this.successMessage = ''
      
      if (!this.validateForm()) {
        return
      }
      
      this.loading = true
      
      try {
        await api.post('/api/auth/change-password', {
          current_password: this.passwordForm.currentPassword,
          new_password: this.passwordForm.newPassword
        })
        
        this.successMessage = '密码修改成功！'
        
        // 2秒后自动关闭模态框
        setTimeout(() => {
          this.hide()
          this.resetForm()
        }, 2000)
        
      } catch (error) {
        console.error('修改密码时出错:', error)
        if (error.response?.status === 400) {
          this.errorMessage = error.response.data.detail || '当前密码错误'
        } else {
          this.errorMessage = '修改密码失败，请重试'
        }
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.form-text {
  font-size: 0.875em;
  color: #6c757d;
}

.alert {
  margin-bottom: 1rem;
}

.spinner-border-sm {
  width: 1rem;
  height: 1rem;
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}
</style>