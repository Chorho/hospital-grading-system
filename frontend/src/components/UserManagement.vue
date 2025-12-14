<template>
  <div class="user-management">
    <h3>用户管理</h3>
    
    <div class="card mb-4">
      <div class="card-body">
        <button class="btn btn-success" @click="showAddModal">添加用户</button>
      </div>
    </div>

    <div class="table-responsive">
      <table class="table table-striped">
        <thead>
          <tr>
            <th>ID</th>
            <th>用户名</th>
            <th>姓名</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.username }}</td>
            <td>{{ user.full_name }}</td>
            <td>{{ user.email }}</td>
            <td>
              <span class="badge" :class="user.is_admin ? 'bg-primary' : 'bg-secondary'">
                {{ user.is_admin ? '管理员' : '普通用户' }}
              </span>
            </td>
            <td>
              <span class="badge" :class="user.is_active ? 'bg-success' : 'bg-danger'">
                {{ user.is_active ? '激活' : '禁用' }}
              </span>
            </td>
            <td>
              <button class="btn btn-sm btn-outline-primary me-1" @click="editUser(user)">编辑</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 添加用户模态框 -->
    <div class="modal fade" id="userModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditing ? '编辑用户' : '添加用户' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitUser">
              <div class="mb-3">
                <label for="username" class="form-label">用户名</label>
                <input type="text" class="form-control" id="username" v-model="currentUser.username" required>
              </div>
              <div class="mb-3">
                <label for="password" class="form-label" v-if="!isEditing">密码</label>
                <input type="password" class="form-control" id="password" v-model="currentUser.password" :required="!isEditing">
              </div>
              <div class="mb-3">
                <label for="fullName" class="form-label">姓名</label>
                <input type="text" class="form-control" id="fullName" v-model="currentUser.full_name">
              </div>
              <div class="mb-3">
                <label for="email" class="form-label">邮箱</label>
                <input type="email" class="form-control" id="email" v-model="currentUser.email">
              </div>
              <div class="mb-3">
                <div class="form-check">
                  <input class="form-check-input" type="checkbox" id="isAdmin" v-model="currentUser.is_admin">
                  <label class="form-check-label" for="isAdmin">管理员权限</label>
                </div>
              </div>
              <div class="text-end">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                <button type="submit" class="btn btn-primary">保存</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap'
import api from '../services/api'

export default {
  name: 'UserManagement',
  data() {
    return {
      users: [],
      currentUser: this.getDefaultUser(),
      isEditing: false,
      modal: null
    }
  },
  async mounted() {
    await this.loadUsers()
    this.modal = new Modal(document.getElementById('userModal'))
  },
  methods: {
    getDefaultUser() {
      return {
        username: '',
        password: '',
        full_name: '',
        email: '',
        is_admin: false
      }
    },
    
    async loadUsers() {
      try {
        const response = await api.get('/api/users')
        this.users = response.data
      } catch (error) {
        console.error('加载用户时出错:', error)
      }
    },
    
    showAddModal() {
      this.currentUser = this.getDefaultUser()
      this.isEditing = false
      this.modal.show()
    },
    
    editUser(user) {
      this.currentUser = { ...user, password: '' }
      this.isEditing = true
      this.modal.show()
    },
    
    async submitUser() {
      try {
        if (this.isEditing) {
          // 编辑用户 - 构建更新数据
          const updateData = {
            username: this.currentUser.username,
            email: this.currentUser.email,
            full_name: this.currentUser.full_name,
            is_admin: this.currentUser.is_admin,
            is_active: this.currentUser.is_active
          }
          
          // 如果有新密码，添加密码字段
          if (this.currentUser.password) {
            updateData.password = this.currentUser.password
          }
          
          await api.put(`/api/users/${this.currentUser.id}`, updateData)
        } else {
          // 创建用户
          await api.post('/api/users', this.currentUser)
        }
        
        this.modal.hide()
        await this.loadUsers()
        alert(this.isEditing ? '用户更新成功' : '用户创建成功')
      } catch (error) {
        console.error('保存用户时出错:', error)
        alert('保存失败: ' + (error.response?.data?.detail || '请重试'))
      }
    }
  }
}
</script>