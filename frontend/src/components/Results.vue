<template>
  <div class="results">
    <h3>考试历史</h3>
    
    <!-- 筛选条件 -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <!-- 用户筛选（仅管理员） -->
          <div v-if="isAdmin" class="col-md-3">
            <label for="userFilter" class="form-label">用户</label>
            <select class="form-select" id="userFilter" v-model="filters.user_id">
              <option value="">全部用户</option>
              <option v-for="user in users" :key="user.id" :value="user.id">{{ user.username }}</option>
            </select>
          </div>
          
          <!-- 考试类型筛选 -->
          <div class="col-md-3">
            <label for="examTypeFilter" class="form-label">考试类型</label>
            <select class="form-select" id="examTypeFilter" v-model="filters.exam_type">
              <option value="">全部类型</option>
              <option value="test">模拟测试</option>
              <option value="training">培训考核</option>
            </select>
          </div>
          
          <!-- 考试类别筛选 -->
          <div class="col-md-3">
            <label for="examCategoryFilter" class="form-label">考试类别</label>
            <select class="form-select" id="examCategoryFilter" v-model="filters.exam_category_id">
              <option value="">全部类别</option>
              <option v-for="category in examCategories" :key="category.id" :value="category.id">
                {{ category.name }}
              </option>
            </select>
          </div>
          
          <!-- 试题类别（试卷类型）筛选 -->
          <div class="col-md-3">
            <label for="paperTypeFilter" class="form-label">试题类别</label>
            <select class="form-select" id="paperTypeFilter" v-model="filters.paper_type">
              <option value="">全部试卷</option>
              <option v-for="paper in paperTypes" :key="paper" :value="paper">{{ paper }}卷</option>
            </select>
          </div>
          
          <!-- 时间筛选 -->
          <div class="col-md-3">
            <label for="startDateFilter" class="form-label">开始时间</label>
            <input type="date" class="form-control" id="startDateFilter" v-model="filters.start_date">
          </div>
          
          <div class="col-md-3">
            <label for="endDateFilter" class="form-label">结束时间</label>
            <input type="date" class="form-control" id="endDateFilter" v-model="filters.end_date">
          </div>
          
          <!-- 考试结果筛选 -->
          <div class="col-md-3">
            <label for="resultFilter" class="form-label">考试结果</label>
            <select class="form-select" id="resultFilter" v-model="filters.is_pass">
              <option value="">全部结果</option>
              <option value="true">合格</option>
              <option value="false">不合格</option>
            </select>
          </div>
          
          <!-- 是否补考筛选 -->
          <div class="col-md-3">
            <label for="retakeFilter" class="form-label">是否补考</label>
            <select class="form-select" id="retakeFilter" v-model="filters.is_retake">
              <option value="">全部</option>
              <option value="true">补考</option>
              <option value="false">正常考试</option>
            </select>
          </div>
          
          <!-- 操作按钮 -->
          <div class="col-md-12 d-flex gap-2 align-items-end">
            <button class="btn btn-primary" @click="loadExamResults">
              <i class="bi bi-search"></i> 查询
            </button>
            <button class="btn btn-secondary" @click="resetFilters">
              <i class="bi bi-arrow-clockwise"></i> 重置
            </button>
            <button class="btn btn-success" @click="exportResults('excel')" :disabled="!examResults.length">
              <i class="bi bi-file-earmark-excel"></i> 导出Excel
            </button>
            <button class="btn btn-danger" @click="exportResults('pdf')" :disabled="!examResults.length">
              <i class="bi bi-file-pdf"></i> 导出PDF
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 考试历史表格 -->
    <div class="card">
      <div class="card-body">
        <div v-if="loading" class="text-center py-4">
          <div class="spinner-border" role="status">
            <span class="visually-hidden">加载中...</span>
          </div>
        </div>
        
        <div v-else class="table-responsive">
          <table class="table table-striped">
            <thead>
              <tr>
                <th v-if="isAdmin">用户</th>
                <th>考试类型</th>
                <th>考试类别</th>
                <th>试题类别</th>
                <th>分数</th>
                <th>结果</th>
                <th>开始时间</th>
                <th>结束时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="result in examResults" :key="result.session_id">
                <td v-if="isAdmin">
                  <div>
                    <strong>{{ result.username }}</strong>
                    <div class="text-muted small">{{ result.full_name }}</div>
                  </div>
                </td>
                <td>
                  <span class="badge" :class="result.exam_type === 'test' ? 'bg-info' : 'bg-warning'">
                    {{ result.exam_type === 'test' ? '模拟测试' : '培训考核' }}
                  </span>
                </td>
                <td>
                  <span v-if="result.exam_category_name" class="badge bg-secondary">
                    {{ result.exam_category_name }}
                  </span>
                  <span v-else class="text-muted">-</span>
                </td>
                <td>{{ result.paper_type }}卷</td>
                <td>
                  <span :class="result.total_score >= 60 ? 'text-success fw-bold' : 'text-danger fw-bold'">
                    {{ result.total_score }}分
                  </span>
                </td>
                <td>
                  <span v-if="result.is_pass" class="badge bg-success">合格</span>
                  <span v-else class="badge bg-danger">不合格</span>
                  <span v-if="result.is_retake" class="badge bg-warning ms-1">补考</span>
                </td>
                <td>{{ formatTime(result.start_time) }}</td>
                <td>{{ formatTime(result.end_time) }}</td>
                <td>
                  <button 
                    class="btn btn-sm btn-outline-primary me-1"
                    @click="viewExamDetail(result.session_id)"
                  >
                    <i class="bi bi-eye"></i> 详情
                  </button>
                  <button 
                    class="btn btn-sm btn-outline-success"
                    @click="exportExamDetail(result.session_id)"
                  >
                    <i class="bi bi-download"></i> 导出
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <!-- 分页 -->
        <div v-if="!loading && examResults.length > 0" class="d-flex justify-content-between align-items-center mt-3">
          <div class="text-muted">
            共 {{ totalCount }} 条记录
          </div>
          <nav>
            <ul class="pagination">
              <li class="page-item" :class="{ disabled: currentPage === 1 }">
                <button class="page-link" @click="changePage(currentPage - 1)">上一页</button>
              </li>
              <li v-for="page in totalPages" :key="page" class="page-item" :class="{ active: page === currentPage }">
                <button class="page-link" @click="changePage(page)">{{ page }}</button>
              </li>
              <li class="page-item" :class="{ disabled: currentPage === totalPages }">
                <button class="page-link" @click="changePage(currentPage + 1)">下一页</button>
              </li>
            </ul>
          </nav>
        </div>
        
        <div v-if="!loading && examResults.length === 0" class="text-center text-muted py-4">
          <p>暂无考试记录</p>
        </div>
      </div>
    </div>

    <!-- 考试详情模态框 -->
    <div v-if="showDetailModal" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5)" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">考试详情</h5>
            <div>
              <button class="btn btn-sm btn-success me-2" @click="exportCurrentExam('pdf')">
                <i class="bi bi-file-pdf"></i> 导出PDF
              </button>
              <button class="btn btn-sm btn-primary" @click="exportCurrentExam('doc')">
                <i class="bi bi-file-earmark-word"></i> 导出Word
              </button>
            </div>
            <button type="button" class="btn-close" @click="closeDetailModal"></button>
          </div>
          <div class="modal-body">
            <div v-if="examDetail" class="exam-detail">
              <!-- 考试概览 -->
              <div class="row mb-4">
                <div class="col-md-3">
                  <div class="card text-center">
                    <div class="card-body">
                      <h6 class="card-title">总分</h6>
                      <h3 :class="examDetail.total_score >= 60 ? 'text-success' : 'text-danger'">
                        {{ examDetail.total_score }}分
                      </h3>
                    </div>
                  </div>
                </div>
                <div class="col-md-3">
                  <div class="card text-center">
                    <div class="card-body">
                      <h6 class="card-title">考试结果</h6>
                      <span v-if="examDetail.is_pass" class="badge bg-success fs-6">合格</span>
                      <span v-else class="badge bg-danger fs-6">不合格</span>
                    </div>
                  </div>
                </div>
                <div class="col-md-3">
                  <div class="card text-center">
                    <div class="card-body">
                      <h6 class="card-title">考试类型</h6>
                      <p class="mb-0">{{ examDetail.exam_type === 'test' ? '模拟测试' : '培训考核' }}</p>
                    </div>
                  </div>
                </div>
                <div class="col-md-3">
                  <div class="card text-center">
                    <div class="card-body">
                      <h6 class="card-title">考试类别</h6>
                      <p class="mb-0">{{ examDetail.exam_category_name || '-' }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div class="row mb-4">
                <div class="col-md-4">
                  <div class="card">
                    <div class="card-body">
                      <h6 class="card-title">试卷类型</h6>
                      <p class="mb-0">{{ examDetail.paper_type }}卷</p>
                    </div>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="card">
                    <div class="card-body">
                      <h6 class="card-title">开始时间</h6>
                      <p class="mb-0">{{ formatTime(examDetail.start_time) }}</p>
                    </div>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="card">
                    <div class="card-body">
                      <h6 class="card-title">结束时间</h6>
                      <p class="mb-0">{{ formatTime(examDetail.end_time) }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 题目详情 -->
              <h5 class="mb-3">答题详情</h5>
              <div class="question-details" id="exam-content">
                <div 
                  v-for="(detail, index) in examDetail.question_details" 
                  :key="detail.question_id"
                  class="card mb-3"
                  :class="detail.is_correct ? 'border-success' : 'border-danger'"
                >
                  <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                      <h6 class="card-title mb-0">第{{ index + 1 }}题 ({{ detail.score }}分)</h6>
                      <div>
                        <span class="badge me-2" :class="detail.question_type === 'choice' ? 'bg-primary' : 'bg-info'">
                          {{ detail.question_type === 'choice' ? '选择题' : '填空题' }}
                        </span>
                        <span 
                          class="badge"
                          :class="detail.is_correct ? 'bg-success' : 'bg-danger'"
                        >
                          {{ detail.is_correct ? '正确' : '错误' }}
                        </span>
                      </div>
                    </div>
                    
                    <p class="card-text fw-bold">{{ detail.question_text }}</p>
                    
                    <!-- 选择题 -->
                    <div v-if="detail.question_type === 'choice'" class="options">
                      <div 
                        v-for="(optionText, optionKey) in detail.options" 
                        :key="optionKey"
                        class="form-check"
                        :class="{
                          'text-success': optionKey === detail.correct_answer,
                          'text-danger': optionKey === detail.user_answer && !detail.is_correct
                        }"
                      >
                        <input 
                          class="form-check-input" 
                          type="radio" 
                          :checked="optionKey === detail.user_answer"
                          disabled
                        >
                        <label class="form-check-label">
                          {{ optionKey }}. {{ optionText }}
                          <span v-if="optionKey === detail.correct_answer" class="badge bg-success ms-1">正确答案</span>
                          <span v-if="optionKey === detail.user_answer && !detail.is_correct" class="badge bg-danger ms-1">你的答案</span>
                          <span v-if="optionKey === detail.user_answer && detail.is_correct" class="badge bg-success ms-1">你的答案</span>
                        </label>
                      </div>
                    </div>
                    
                    <!-- 填空题 -->
                    <div v-else-if="detail.question_type === 'fill_blank'" class="fill-blank">
                      <div class="mb-2">
                        <strong>你的答案：</strong>
                        <span :class="detail.is_correct ? 'text-success' : 'text-danger'">
                          {{ detail.user_answer || '未作答' }}
                        </span>
                      </div>
                      <div v-if="!detail.is_correct">
                        <strong>正确答案：</strong>
                        <span class="text-success">{{ detail.correct_answer }}</span>
                      </div>
                    </div>
                    
                    <!-- 答案解析 -->
                    <div v-if="detail.explanation" class="explanation mt-3 p-3 bg-light rounded">
                      <strong>题目解析：</strong>
                      <div>{{ detail.explanation }}</div>
                    </div>
                    
                    <div class="mt-2 text-muted small">
                      <span>得分：{{ detail.obtained_score }}分</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else class="text-center py-4">
              <div class="spinner-border" role="status">
                <span class="visually-hidden">加载中...</span>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeDetailModal">关闭</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../services/api'
import html2pdf from 'html2pdf.js'
import * as XLSX from 'xlsx'

export default {
  name: 'Results',
  data() {
    return {
      examResults: [],
      examDetail: null,
      loading: false,
      showDetailModal: false,
      currentUser: null,
      users: [],
      examCategories: [],
      paperTypes: ['A', 'B', 'C', 'D'],
      
      // 筛选条件
      filters: {
        user_id: '',
        exam_type: '',
        exam_category_id: '',
        paper_type: '',
        start_date: '',
        end_date: '',
        is_pass: '',
        is_retake: '',
        page: 1,
        limit: 20
      },
      
      // 分页信息
      totalCount: 0,
      currentPage: 1,
      totalPages: 1
    }
  },
  computed: {
    isAdmin() {
      return this.currentUser && this.currentUser.is_admin
    }
  },
  async mounted() {
    await this.loadCurrentUser()
    await this.loadFilterOptions()
    await this.loadExamResults()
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

    async loadFilterOptions() {
      try {
        // 加载用户列表（仅管理员）
        if (this.isAdmin) {
          const usersResponse = await api.get('/api/users')
          this.users = usersResponse.data
        }
        
        // 加载考试类别
        const categoriesResponse = await api.get('/api/exams/categories')
        this.examCategories = categoriesResponse.data
        
        // 加载试卷类型
        const savedPaperTypes = localStorage.getItem('paperTypes')
        if (savedPaperTypes) {
          this.paperTypes = JSON.parse(savedPaperTypes)
        }
      } catch (error) {
        console.error('加载筛选选项时出错:', error)
      }
    },

    async loadExamResults() {
      this.loading = true
      try {
        // 构建查询参数
        const params = {}
        
        // 如果是普通用户，只查询自己的考试记录
        if (!this.isAdmin) {
          params.user_id = this.currentUser.id
        } else if (this.filters.user_id) {
          params.user_id = this.filters.user_id
        }
        
        // 添加其他筛选条件
        if (this.filters.exam_type) params.exam_type = this.filters.exam_type
        if (this.filters.exam_category_id) params.exam_category_id = this.filters.exam_category_id
        if (this.filters.paper_type) params.paper_type = this.filters.paper_type
        if (this.filters.is_pass !== '') params.is_pass = this.filters.is_pass === 'true'
        if (this.filters.is_retake !== '') params.is_retake = this.filters.is_retake === 'true'
        
        // 时间筛选
        if (this.filters.start_date) {
          params.start_date = new Date(this.filters.start_date + 'T00:00:00').toISOString()
        }
        if (this.filters.end_date) {
          params.end_date = new Date(this.filters.end_date + 'T23:59:59').toISOString()
        }
        
        // 分页参数
        params.page = this.currentPage
        params.limit = this.filters.limit
        
        // 调用API
        const response = await api.get('/api/exams/user-results', { params })
        
        // 处理返回数据
        if (Array.isArray(response.data)) {
          this.examResults = response.data
          this.totalCount = response.data.length
          this.totalPages = Math.ceil(this.totalCount / this.filters.limit)
        } else {
          this.examResults = response.data.results || response.data.items || []
          this.totalCount = response.data.total || response.data.count || this.examResults.length
          this.totalPages = Math.ceil(this.totalCount / this.filters.limit)
        }
      } catch (error) {
        console.error('加载考试结果时出错:', error)
        alert('加载考试历史失败')
        this.examResults = []
        this.totalCount = 0
        this.totalPages = 1
      } finally {
        this.loading = false
      }
    },

    async viewExamDetail(sessionId) {
      try {
        this.loading = true
        const response = await api.get(`/api/exams/detail/${sessionId}`)
        this.examDetail = response.data
        
        // 确保数据格式正确
        if (this.examDetail.question_details) {
          // 处理选项字段，确保是对象而不是字符串
          this.examDetail.question_details = this.examDetail.question_details.map(detail => {
            if (detail.options && typeof detail.options === 'string') {
              try {
                detail.options = JSON.parse(detail.options)
              } catch (e) {
                console.error('解析选项JSON失败:', e)
                detail.options = {}
              }
            }
            return detail
          })
        }
        
        this.showDetailModal = true
      } catch (error) {
        console.error('加载考试详情时出错:', error)
        alert('加载考试详情失败: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.loading = false
      }
    },

    async exportExamDetail(sessionId) {
      try {
        this.loading = true
        const response = await api.get(`/api/exams/detail/${sessionId}`)
        const examData = response.data
        await this.exportExamToPDF(examData)
      } catch (error) {
        console.error('导出考试详情时出错:', error)
        alert('导出考试详情失败: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.loading = false
      }
    },

    exportCurrentExam(format) {
      if (!this.examDetail) {
        alert('请先加载考试详情')
        return
      }
      
      if (format === 'pdf') {
        this.exportExamToPDF(this.examDetail)
      } else if (format === 'doc') {
        this.exportExamToDoc(this.examDetail)
      }
    },

    exportExamToPDF(examData) {
      try {
        // 确保数据有效
        if (!examData || !examData.question_details) {
          alert('考试数据不完整，无法导出')
          return
        }
        
        // 创建HTML内容
        const content = document.createElement('div')
        content.style.padding = '20px'
        content.style.fontFamily = 'Arial, sans-serif'
        
        // 基本信息
        content.innerHTML = `
          <div style="text-align: center; margin-bottom: 30px;">
            <h2 style="color: #333; margin-bottom: 10px;">考试详情报告</h2>
            <p style="color: #666;">生成时间: ${new Date().toLocaleString('zh-CN')}</p>
          </div>
          
          <div style="margin-bottom: 30px; background: #f8f9fa; padding: 20px; border-radius: 8px;">
            <h3 style="color: #333; margin-bottom: 15px;">考试信息</h3>
            <table style="width: 100%; border-collapse: collapse;">
              <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>考生姓名:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${examData.username || '-'}</td>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>考试类型:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${examData.exam_type === 'test' ? '模拟测试' : '培训考核'}</td>
              </tr>
              <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>考试类别:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${examData.exam_category_name || '-'}</td>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>试卷类型:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${examData.paper_type || '-'}卷</td>
              </tr>
              <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>总分:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd; ${examData.total_score >= 60 ? 'color: green; font-weight: bold;' : 'color: red; font-weight: bold;'}">
                  ${examData.total_score || 0}分
                </td>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>结果:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">
                  <span style="${examData.is_pass ? 'color: green;' : 'color: red;'}">
                    ${examData.is_pass ? '合格' : '不合格'}
                  </span>
                </td>
              </tr>
              <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>开始时间:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${this.formatTime(examData.start_time)}</td>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>结束时间:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">${this.formatTime(examData.end_time)}</td>
              </tr>
              <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>是否补考:</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;" colspan="3">
                  ${examData.is_retake ? '是' : '否'}
                </td>
              </tr>
            </table>
          </div>
          
          <div>
            <h3 style="color: #333; margin-bottom: 15px;">答题详情</h3>
        `
        
        // 添加题目详情
        examData.question_details.forEach((detail, index) => {
          let optionsHtml = ''
          if (detail.question_type === 'choice' && detail.options) {
            // 选择题
            Object.entries(detail.options || {}).forEach(([key, value]) => {
              const isCorrect = key === detail.correct_answer
              const isUserAnswer = key === detail.user_answer
              const textColor = isCorrect ? 'green' : (isUserAnswer && !detail.is_correct ? 'red' : 'black')
              
              optionsHtml += `
                <div style="margin: 5px 0; color: ${textColor}; ${isUserAnswer ? 'font-weight: bold;' : ''}">
                  ${key}. ${value}
                  ${isCorrect ? ' ✓ 正确答案' : ''}
                  ${isUserAnswer && !detail.is_correct ? ' ✗ 你的答案' : ''}
                  ${isUserAnswer && detail.is_correct ? ' ✓ 你的答案' : ''}
                </div>
              `
            })
          } else {
            // 填空题
            optionsHtml = `
              <div style="margin: 5px 0;">
                <strong>你的答案:</strong> 
                <span style="${detail.is_correct ? 'color: green;' : 'color: red;'}">
                  ${detail.user_answer || '未作答'}
                </span>
              </div>
            `
            if (!detail.is_correct) {
              optionsHtml += `
                <div style="margin: 5px 0;">
                  <strong>正确答案:</strong>
                  <span style="color: green;">${detail.correct_answer || ''}</span>
                </div>
              `
            }
          }
          
          const borderColor = detail.is_correct ? 'green' : 'red'
          
          content.innerHTML += `
            <div style="margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-left: 4px solid ${borderColor}; border-radius: 4px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <h4 style="margin: 0; color: #333;">第${index + 1}题 (${detail.score || 0}分)</h4>
                <span style="padding: 4px 8px; background: ${detail.is_correct ? 'green' : 'red'}; color: white; border-radius: 4px; font-size: 12px;">
                  ${detail.is_correct ? '正确' : '错误'}
                </span>
              </div>
              
              <div style="margin-bottom: 10px;">
                <strong>题目:</strong> ${detail.question_text || ''}
              </div>
              
              <div style="margin-bottom: 10px;">
                ${optionsHtml}
              </div>
              
              ${detail.explanation ? `
                <div style="margin-top: 10px; padding: 10px; background: #f8f9fa; border-radius: 4px;">
                  <strong>题目解析:</strong> ${detail.explanation}
                </div>
              ` : ''}
              
              <div style="margin-top: 10px; color: #666; font-size: 14px;">
                得分: ${detail.obtained_score || 0}分
              </div>
            </div>
          `
        })
        
        content.innerHTML += '</div>'
        
        // 生成PDF
        const opt = {
          margin: 0.5,
          filename: `考试详情_${examData.username || '未知'}_${this.formatTime(examData.end_time).replace(/[:\s]/g, '_')}.pdf`,
          image: { type: 'jpeg', quality: 0.98 },
          html2canvas: { 
            scale: 2,
            useCORS: true,
            logging: false
          },
          jsPDF: { 
            unit: 'mm', 
            format: 'a4', 
            orientation: 'portrait' 
          }
        }
        
        // 使用Promise确保PDF生成完成
        html2pdf().set(opt).from(content).save().then(() => {
          console.log('PDF导出成功')
        }).catch(error => {
          console.error('PDF导出失败:', error)
          alert('PDF导出失败，请重试')
        })
        
      } catch (error) {
        console.error('导出考试详情时出错:', error)
        alert('导出失败: ' + error.message)
      }
    },

    exportExamToDoc(examData) {
      // 创建Word文档内容
      const content = `
        考试详情报告
        
        考试信息：
        考生姓名：${examData.username}
        考试类型：${examData.exam_type === 'test' ? '模拟测试' : '培训考核'}
        考试类别：${examData.exam_category_name || '-'}
        试卷类型：${examData.paper_type}卷
        总分：${examData.total_score}分
        结果：${examData.is_pass ? '合格' : '不合格'}
        开始时间：${this.formatTime(examData.start_time)}
        结束时间：${this.formatTime(examData.end_time)}
        
        答题详情：
        
        ${examData.question_details.map((detail, index) => {
          let optionsText = ''
          if (detail.question_type === 'choice') {
            Object.entries(detail.options || {}).forEach(([key, value]) => {
              const isCorrect = key === detail.correct_answer
              const isUserAnswer = key === detail.user_answer
              optionsText += `${key}. ${value} ${isCorrect ? '✓ 正确答案' : ''} ${isUserAnswer && !detail.is_correct ? '✗ 你的答案' : ''} ${isUserAnswer && detail.is_correct ? '✓ 你的答案' : ''}\n`
            })
          } else {
            optionsText = `你的答案：${detail.user_answer || '未作答'} ${detail.is_correct ? '✓' : '✗'}`
            if (!detail.is_correct) {
              optionsText += `\n正确答案：${detail.correct_answer}`
            }
          }
          
          return `第${index + 1}题 (${detail.score}分)
题目：${detail.question_text}
${optionsText}
${detail.explanation ? `题目解析：${detail.explanation}` : ''}
得分：${detail.obtained_score}分

`
        }).join('\n')}
      `
      
      // 创建Blob并下载
      const blob = new Blob([content], { type: 'application/msword' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `考试详情_${examData.username}_${this.formatTime(examData.end_time).replace(/[:\s]/g, '_')}.doc`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    },

    exportResults(format) {
      if (format === 'excel') {
        this.exportToExcel()
      } else if (format === 'pdf') {
        this.exportToPDF()
      }
    },

    exportToExcel() {
      // 准备数据
      const data = this.examResults.map(result => ({
        '用户': result.username,
        '考试类型': result.exam_type === 'test' ? '模拟测试' : '培训考核',
        '考试类别': result.exam_category_name || '',
        '试题类别': result.paper_type ? `${result.paper_type}卷` : '',
        '分数': result.total_score,
        '结果': result.is_pass ? '合格' : '不合格',
        '是否补考': result.is_retake ? '是' : '否',
        '开始时间': this.formatTime(result.start_time),
        '结束时间': this.formatTime(result.end_time)
      }))
      
      // 创建工作簿和工作表
      const wb = XLSX.utils.book_new()
      const ws = XLSX.utils.json_to_sheet(data)
      
      // 设置列宽
      const colWidths = [
        { wch: 15 }, // 用户
        { wch: 10 }, // 考试类型
        { wch: 15 }, // 考试类别
        { wch: 10 }, // 试题类别
        { wch: 8 },  // 分数
        { wch: 8 },  // 结果
        { wch: 8 },  // 是否补考
        { wch: 20 }, // 开始时间
        { wch: 20 }  // 结束时间
      ]
      ws['!cols'] = colWidths
      
      // 添加工作表到工作簿
      XLSX.utils.book_append_sheet(wb, ws, '考试历史')
      
      // 生成Excel文件并下载
      const date = new Date().toISOString().split('T')[0]
      XLSX.writeFile(wb, `考试历史_${date}.xlsx`)
    },

    exportToPDF() {
      // 创建HTML内容
      const content = document.createElement('div')
      content.style.padding = '20px'
      content.innerHTML = `
        <h2 style="text-align: center; margin-bottom: 30px;">考试历史报告</h2>
        <p style="text-align: center; color: #666; margin-bottom: 30px;">生成时间：${new Date().toLocaleString('zh-CN')}</p>
        <table style="width: 100%; border-collapse: collapse;">
          <thead>
            <tr>
              ${this.isAdmin ? '<th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">用户</th>' : ''}
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">考试类型</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">考试类别</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">试题类别</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">分数</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">结果</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">开始时间</th>
              <th style="border: 1px solid #ddd; padding: 10px; background-color: #f5f5f5;">结束时间</th>
            </tr>
          </thead>
          <tbody>
      `
      
      // 添加表格行
      this.examResults.forEach(result => {
        content.innerHTML += `
          <tr>
            ${this.isAdmin ? `<td style="border: 1px solid #ddd; padding: 8px;">${result.username}</td>` : ''}
            <td style="border: 1px solid #ddd; padding: 8px;">${result.exam_type === 'test' ? '模拟测试' : '培训考核'}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">${result.exam_category_name || '-'}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">${result.paper_type ? `${result.paper_type}卷` : '-'}</td>
            <td style="border: 1px solid #ddd; padding: 8px; ${result.total_score >= 60 ? 'color: green;' : 'color: red;'}">${result.total_score}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">${result.is_pass ? '合格' : '不合格'}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">${this.formatTime(result.start_time)}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">${this.formatTime(result.end_time)}</td>
          </tr>
        `
      })
      
      content.innerHTML += `
          </tbody>
        </table>
        <p style="margin-top: 30px; text-align: center; color: #666;">共 ${this.totalCount} 条记录</p>
      `
      
      // 生成PDF
      const opt = {
        margin: 1,
        filename: `考试历史报告_${new Date().toISOString().split('T')[0]}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'in', format: 'letter', orientation: 'landscape' }
      }
      
      html2pdf().set(opt).from(content).save()
    },

    resetFilters() {
      this.filters = {
        user_id: '',
        exam_type: '',
        exam_category_id: '',
        paper_type: '',
        start_date: '',
        end_date: '',
        is_pass: '',
        is_retake: '',
        page: 1,
        limit: 20
      }
      this.currentPage = 1
      this.loadExamResults()
    },

    changePage(page) {
      if (page < 1 || page > this.totalPages) return
      this.currentPage = page
      this.filters.page = page
      this.loadExamResults()
    },

    closeDetailModal() {
      this.showDetailModal = false
      this.examDetail = null
    },

    formatTime(timeString) {
      if (!timeString) return '-'
      
      try {
        const date = new Date(timeString)
        if (isNaN(date.getTime())) return '-'
        
        return date.toLocaleString('zh-CN', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
          hour12: false
        })
      } catch (error) {
        console.error('时间格式化错误:', error)
        return '-'
      }
    }
  }
}
</script>

<style scoped>
.results {
  padding: 20px;
}

.card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  border-radius: 12px;
}

.table th {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  font-weight: 600;
  padding: 12px 15px;
}

.table td {
  padding: 12px 15px;
  vertical-align: middle;
  border-color: #f1f5f9;
}

.badge {
  font-size: 0.75em;
}

.question-details .card {
  border-left: 4px solid;
}

.options .form-check {
  margin-bottom: 8px;
  padding-left: 0;
}

.options .form-check-input {
  margin-right: 8px;
}

.fill-blank {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

.explanation {
  border-left: 4px solid #007bff;
}

.pagination .page-item.active .page-link {
  background-color: #667eea;
  border-color: #667eea;
}

.modal-xl {
  max-width: 1200px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .results {
    padding: 10px;
  }
  
  .table-responsive {
    font-size: 0.9em;
  }
  
  .modal-dialog {
    margin: 0.5rem;
    max-width: calc(100% - 1rem);
  }
  
  .modal-body {
    padding: 1rem;
    max-height: 60vh;
  }
}
</style>