<template>
  <div class="exam-container">
    <!-- 考试开始前的界面 -->
    <div v-if="!examStarted && !examFinished" class="text-center">
      <h3 class="exam-title">{{ examType === 'test' ? '模拟测试' : '培训考核' }}</h3>
      
      <div class="exam-start-card">
        <div class="card">
          <div class="card-body">
            <h5 class="card-title">考试说明</h5>
            <p class="card-text mb-4">请选择试卷类型开始考试</p>
            
            <!-- 考试类别和试题类别选择 -->
            <div class="row g-4">
              <!-- 考试类别 -->
              <div class="col-md-6">
                <div class="form-group">
                  <label class="form-label fw-bold mb-2">
                    <i class="bi bi-journal-bookmark me-2"></i>考试类别
                  </label>
                  <select 
                    class="form-select form-select-lg" 
                    v-model="selectedExamCategoryId"
                    @change="onCategoryChange"
                  >
                    <option value="" disabled selected>请选择考试类别</option>
                    <option v-for="category in examCategories" 
                            :key="category.id" 
                            :value="category.id">
                      {{ category.name }}
                    </option>
                  </select>
                  <div class="form-text mt-2">
                    例如：医师、护士电子化注册信息系统等
                  </div>
                </div>
              </div>
              
              <!-- 试题类别 -->
              <div class="col-md-6">
                <div class="form-group">
                  <label class="form-label fw-bold mb-2">
                    <i class="bi bi-card-checklist me-2"></i>试题类别
                  </label>
                  <select 
                    class="form-select form-select-lg" 
                    v-model="selectedQuestionTypeId"
                    :disabled="!selectedExamCategoryId"
                  >
                    <option value="" disabled selected>请选择试题类别</option>
                    <option v-for="type in questionTypes" 
                            :key="type.id" 
                            :value="type.id">
                      {{ type.code }}卷
                    </option>
                  </select>
                  <div class="form-text mt-2">
                    例如：A卷、B卷、C卷、D卷等
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 选中状态提示 -->
            <div v-if="currentExamCategoryName || currentQuestionTypeName" 
                 class="selection-preview mt-4 alert alert-info">
              <div class="d-flex align-items-center">
                <i class="bi bi-check-circle-fill me-2"></i>
                <div>
                  <span v-if="currentExamCategoryName" class="me-3">
                    考试类别：<strong>{{ currentExamCategoryName }}</strong>
                  </span>
                  <span v-if="currentQuestionTypeName">
                    试题类别：<strong>{{ currentQuestionTypeName }}卷</strong>
                  </span>
                </div>
              </div>
            </div>
            
            <!-- 开始考试按钮 -->
            <div class="mt-5">
              <button 
                class="btn btn-primary btn-lg px-5 py-3" 
                @click="startExam"
                :disabled="!canStartExam"
              >
                <i class="bi bi-play-fill me-2"></i>
                开始考试
              </button>
              <p v-if="!canStartExam" class="text-muted mt-3">
                请先选择考试类别和试题类别
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 考试进行中的界面 -->
    <div v-else-if="examStarted && !examFinished">
      <div class="exam-header">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h3 class="mb-2">
              <span class="exam-type-badge">{{ examType === 'test' ? '模拟测试' : '培训考核' }}</span>
              <span v-if="currentExamCategoryName" class="category-badge">{{ currentExamCategoryName }}</span>
              <span v-if="currentQuestionTypeName" class="type-badge">{{ currentQuestionTypeName }}卷</span>
            </h3>
          </div>
          <div class="exam-controls">
            <div class="time-display bg-dark text-white px-3 py-2 rounded mb-2">
              <i class="bi bi-clock-history me-2"></i>
              剩余时间: <span class="fw-bold">{{ formatTime(remainingTime) }}</span>
            </div>
            <button class="btn btn-success btn-lg w-100" @click="submitExam">
              <i class="bi bi-send-check me-2"></i>
              提交试卷
            </button>
          </div>
        </div>

        <!-- 进度条 -->
        <div class="card mb-4">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <span>答题进度</span>
              <span>{{ answeredCount }}/{{ questions.length }} 题</span>
            </div>
            <div class="progress" style="height: 10px;">
              <div class="progress-bar" :style="{ width: progressPercentage + '%' }"></div>
            </div>
            <div class="text-center mt-2">
              <small class="text-muted">已完成 {{ progressPercentage }}%</small>
            </div>
          </div>
        </div>

        <!-- 题目列表 -->
        <div class="question-list">
          <div v-for="(question, index) in questions" :key="question.id" class="card mb-4">
            <div class="card-header bg-light">
              <h5 class="mb-0">
                <span class="badge bg-secondary me-2">第{{ index + 1 }}题</span>
                <span class="badge bg-warning">{{ question.score }}分</span>
              </h5>
            </div>
            <div class="card-body">
              <p class="question-text fs-5 mb-4">{{ question.question_text }}</p>
              
              <!-- 选择题 -->
              <div v-if="question.question_type === 'choice'" class="choice-options">
                <div v-for="(optionText, optionKey) in question.options" 
                     :key="optionKey" 
                     class="form-check mb-3">
                  <input 
                    class="form-check-input" 
                    type="radio" 
                    :name="'question_' + question.id" 
                    :id="'q' + question.id + '_' + optionKey"
                    :value="optionKey"
                    v-model="userAnswers[question.id]"
                    @change="saveAnswer(question.id, optionKey)"
                  >
                  <label class="form-check-label fs-6" :for="'q' + question.id + '_' + optionKey">
                    <span class="fw-bold me-2">{{ optionKey }}.</span>
                    {{ optionText }}
                  </label>
                </div>
              </div>
              
              <!-- 填空题 -->
              <div v-else-if="question.question_type === 'fill_blank'">
                <label class="form-label fw-bold mb-2">填写答案：</label>
                <textarea 
                  class="form-control" 
                  rows="3" 
                  :value="userAnswers[question.id] || ''"
                  @input="saveAnswer(question.id, $event.target.value)"
                  placeholder="请输入答案..."
                ></textarea>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 考试完成后的界面 -->
    <div v-else-if="examFinished">
      <div class="text-center">
        <h2 class="mb-4">
          <i class="bi bi-trophy me-2"></i>
          考试完成
        </h2>
        
        <div class="result-card">
          <div class="card">
            <div class="card-body">
              
              <!-- 合格状态 -->
              <div v-if="examResult.is_pass" class="alert alert-success mb-4">
                <div class="d-flex align-items-center">
                  <i class="bi bi-check-circle-fill fs-1 me-3"></i>
                  <div class="text-start">
                    <h4 class="alert-heading mb-2">考试合格！</h4>
                    <div class="score-display">
                      <span class="display-2 fw-bold">{{ examResult.total_score }}</span>
                      <span class="fs-3">分</span>
                    </div>
                    <p class="mb-0 mt-2">恭喜您通过考试！</p>
                  </div>
                </div>
              </div>
              
              <!-- 不合格状态 -->
              <div v-else class="alert alert-danger mb-4">
                <div class="d-flex align-items-center">
                  <i class="bi bi-x-circle-fill fs-1 me-3"></i>
                  <div class="text-start">
                    <h4 class="alert-heading mb-2">考试不合格</h4>
                    <div class="score-display">
                      <span class="display-2 fw-bold">{{ examResult.total_score }}</span>
                      <span class="fs-3">分</span>
                    </div>
                    <p class="mb-2">合格分数线：<strong>60分</strong></p>
                    <p class="mb-3">您的成绩未达到合格标准</p>
                    <button class="btn btn-warning btn-lg" @click="requestRetake" :disabled="retakeLoading">
                      <i class="bi bi-arrow-clockwise me-2"></i>
                      {{ retakeLoading ? '申请中...' : '申请补考' }}
                    </button>
                  </div>
                </div>
              </div>
              
              <!-- 考试详情 -->
              <div class="exam-info mt-4">
                <div class="row g-3">
                  <div class="col-md-4">
                    <div class="info-item p-3 bg-light rounded">
                      <i class="bi bi-journal text-primary me-2"></i>
                      <span>考试类型：</span>
                      <strong>{{ examType === 'test' ? '模拟测试' : '培训考核' }}</strong>
                    </div>
                  </div>
                  <div v-if="currentExamCategoryName" class="col-md-4">
                    <div class="info-item p-3 bg-light rounded">
                      <i class="bi bi-tags text-info me-2"></i>
                      <span>考试类别：</span>
                      <strong>{{ currentExamCategoryName }}</strong>
                    </div>
                  </div>
                  <div v-if="currentQuestionTypeName" class="col-md-4">
                    <div class="info-item p-3 bg-light rounded">
                      <i class="bi bi-card-checklist text-success me-2"></i>
                      <span>试题类别：</span>
                      <strong>{{ currentQuestionTypeName }}卷</strong>
                    </div>
                  </div>
                </div>
                
                <div class="row mt-3">
                  <div class="col-md-6">
                    <div class="info-item p-3 bg-light rounded">
                      <i class="bi bi-clock text-secondary me-2"></i>
                      <span>完成时间：</span>
                      <strong>{{ formatTime(examResult.end_time) }}</strong>
                    </div>
                  </div>
                  <div class="col-md-6">
                    <div v-if="examResult.is_retake" class="info-item p-3 bg-warning bg-opacity-10 rounded">
                      <i class="bi bi-exclamation-triangle text-warning me-2"></i>
                      <span>本次为补考</span>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- 操作按钮 -->
              <div class="action-buttons mt-5 pt-4 border-top">
                <button class="btn btn-primary btn-lg me-3 mb-2" @click="restartExam">
                  <i class="bi bi-arrow-repeat me-2"></i>
                  重新考试
                </button>
                <button class="btn btn-secondary btn-lg me-3 mb-2" @click="viewResults">
                  <i class="bi bi-bar-chart me-2"></i>
                  查看历史成绩
                </button>
                <button class="btn btn-outline-secondary btn-lg mb-2" @click="goBack">
                  <i class="bi bi-house-door me-2"></i>
                  返回首页
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../services/api'

export default {
  name: 'Exam',
  props: {
    type: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      examType: this.type,
      examStarted: false,
      examFinished: false,
      questions: [],
      userAnswers: {},
      examSession: null,
      examResult: null,
      remainingTime: 7200,
      timer: null,
      retakeLoading: false,
      isSubmitting: false,
      
      examCategories: [],
      questionTypes: [],
      selectedExamCategoryId: null,
      selectedQuestionTypeId: null
    }
  },
  computed: {
    answeredCount() {
      return Object.keys(this.userAnswers).length
    },
    progressPercentage() {
      if (this.questions.length === 0) return 0
      return Math.round((this.answeredCount / this.questions.length) * 100)
    },
    canStartExam() {
      return this.selectedExamCategoryId && this.selectedQuestionTypeId
    },
    currentExamCategoryName() {
      if (!this.selectedExamCategoryId) return ''
      const category = this.examCategories.find(c => c.id === this.selectedExamCategoryId)
      return category ? category.name : ''
    },
    currentQuestionTypeName() {
      if (!this.selectedQuestionTypeId) return ''
      const type = this.questionTypes.find(t => t.id === this.selectedQuestionTypeId)
      return type ? type.code : ''  // 这里改为显示code字段
    }
  },
  watch: {
    // 监听路由参数变化，在考试没开始前更新考试类型
    '$route.params.type': {
      handler(newType) {
        // 只有在考试没开始前才更新考试类型
        if (!this.examStarted && !this.examFinished) {
          this.examType = newType
          // 重置选择
          this.resetExamState()
          this.loadExamCategories()
        }
      },
      immediate: true
    }
  },
  // 组件内路由守卫 - 只在考试进行中时阻止离开
  beforeRouteLeave(to, from, next) {
    // 只有在考试进行中且不是切换到其他考试类型时才阻止
    if (this.examStarted && !this.examFinished && !to.path.includes('/exam/')) {
      const confirmLeave = confirm('考试正在进行中，确定要离开吗？您的进度将不会保存。')
      if (confirmLeave) {
        // 用户确认离开，停止考试
        if (this.timer) {
          clearInterval(this.timer)
        }
        this.examStarted = false
        this.examFinished = false
        next()
      } else {
        next(false)
      }
    } else {
      next()
    }
  },
  // 组件内路由更新守卫 - 允许切换考试类型
  beforeRouteUpdate(to, from, next) {
    // 允许切换考试类型，只在考试进行中时给出提示
    if (this.examStarted && !this.examFinished) {
      const confirmSwitch = confirm('考试正在进行中，确定要切换考试类型吗？当前考试进度将丢失。')
      if (confirmSwitch) {
        // 用户确认切换，重置考试状态
        if (this.timer) {
          clearInterval(this.timer)
        }
        this.resetExamState()
        next()
      } else {
        next(false)
      }
    } else {
      // 考试未开始或已结束，允许切换
      this.resetExamState()
      next()
    }
  },
  async mounted() {
    await this.loadExamCategories()
    await this.checkUnfinishedExam()
  },
  beforeUnmount() {
    if (this.timer) {
      clearInterval(this.timer)
    }
  },
  methods: {
    async loadExamCategories() {
      try {
        const response = await api.get('/api/exams/categories', {
          params: { is_active: true }
        })
        this.examCategories = response.data
      } catch (error) {
        console.error('加载考试类别失败:', error)
      }
    },
    
    async onCategoryChange() {
      if (!this.selectedExamCategoryId) {
        this.questionTypes = []
        this.selectedQuestionTypeId = null
        return
      }
      
      try {
        const response = await api.get('/api/exams/question-types', {
          params: {
            exam_category_id: this.selectedExamCategoryId,
            is_active: true
          }
        })
        this.questionTypes = response.data
        
        // 如果有默认类型，自动选择
        const defaultType = this.questionTypes.find(type => type.is_default)
        if (defaultType) {
          this.selectedQuestionTypeId = defaultType.id
        } else if (this.questionTypes.length > 0) {
          this.selectedQuestionTypeId = this.questionTypes[0].id
        }
      } catch (error) {
        console.error('加载试题类别失败:', error)
        this.questionTypes = []
        this.selectedQuestionTypeId = null
      }
    },
    
    resetExamState() {
      this.examStarted = false
      this.examFinished = false
      this.questions = []
      this.userAnswers = {}
      this.examSession = null
      this.examResult = null
      this.remainingTime = 7200
      this.selectedExamCategoryId = null
      this.selectedQuestionTypeId = null
      this.questionTypes = []
      
      if (this.timer) {
        clearInterval(this.timer)
        this.timer = null
      }
    },

    async checkUnfinishedExam() {
      try {
        const response = await api.get('/api/exams/sessions')
        const sessions = response.data
        
        const unfinishedSession = sessions.find(session => 
          session.status === 'in_progress' && 
          session.exam_type === this.examType &&
          session.user_id === this.getCurrentUserId()
        )
        
        if (unfinishedSession) {
          this.selectedExamCategoryId = unfinishedSession.exam_category_id || null
          this.examSession = unfinishedSession
          this.userAnswers = unfinishedSession.answers || {}
          
          if (this.selectedExamCategoryId) {
            await this.onCategoryChange()
            if (unfinishedSession.paper_type && this.questionTypes.length > 0) {
              const matchedType = this.questionTypes.find(t => t.code === unfinishedSession.paper_type)
              if (matchedType) {
                this.selectedQuestionTypeId = matchedType.id
              }
            }
          }
          
          await this.loadQuestions()
          this.startExamTimer()
          this.examStarted = true
        }
      } catch (error) {
        console.error('检查未完成考试时出错:', error)
      }
    },

    getCurrentUserId() {
      const token = localStorage.getItem('token')
      if (token) {
        try {
          const payload = JSON.parse(atob(token.split('.')[1]))
          return payload.user_id || payload.sub
        } catch (e) {
          console.error('解析token失败:', e)
          return null
        }
      }
      return null
    },
    
    async startExam() {
      if (!this.canStartExam) {
        alert('请先选择考试类别和试题类别')
        return
      }
      
      try {
        const selectedType = this.questionTypes.find(t => t.id === this.selectedQuestionTypeId)
        const paperType = selectedType ? selectedType.code : null
        
        const response = await api.post('/api/exams/start', {
          exam_type: this.examType,
          paper_type: paperType,
          exam_category_id: this.selectedExamCategoryId,
          question_type_id: this.selectedQuestionTypeId
        })
        
        this.examSession = response.data
        this.userAnswers = {}
        
        await this.loadQuestions()
        this.startExamTimer()
        this.examStarted = true
        
      } catch (error) {
        console.error('开始考试时出错:', error)
        alert('开始考试失败，请重试')
      }
    },
    
    async submitExam() {
      if (!this.examSession || !this.examSession.id) {
        alert('考试会话不存在，请重新开始考试')
        return
      }
      
      if (!confirm('确定要提交试卷吗？提交后不能修改！')) {
        return
      }
      
      this.isSubmitting = true
      
      try {
        // 使用正确的session_id提交考试
        const response = await api.post('/api/exams/submit', null, {
          params: { session_id: this.examSession.id }
        })
        
        this.examResult = response.data
        this.examFinished = true
        this.examStarted = false
        
        // 清除定时器
        if (this.timer) {
          clearInterval(this.timer)
          this.timer = null
        }
        
        // 显示考试结果
        alert(`考试提交成功！\n总分：${this.examResult.total_score}分\n结果：${this.examResult.total_score >= 60 ? '合格' : '不合格'}`)
        
      } catch (error) {
        console.error('提交考试时出错:', error)
        
        // 显示详细的错误信息
        let errorMessage = '提交考试失败'
        if (error.response) {
          if (error.response.data && error.response.data.detail) {
            errorMessage += `: ${error.response.data.detail}`
          } else if (error.response.status === 422) {
            errorMessage += ': 请求数据格式错误，请检查考试会话ID'
          } else if (error.response.status === 404) {
            errorMessage += ': 考试会话不存在'
          } else if (error.response.status === 400) {
            errorMessage += ': 考试已结束'
          }
        } else if (error.message) {
          errorMessage += `: ${error.message}`
        }
        
        alert(errorMessage)
      } finally {
        this.isSubmitting = false
      }
    },

    async loadQuestions() {
      try {
        const selectedType = this.questionTypes.find(t => t.id === this.selectedQuestionTypeId)
        const paperType = selectedType ? selectedType.code : null
        
        const response = await api.get('/api/exams/questions', {
          params: {
            exam_type: this.examType,
            paper_type: paperType,
            exam_category_id: this.selectedExamCategoryId,
            question_type_id: this.selectedQuestionTypeId
          }
        })
        
        this.questions = response.data
      } catch (error) {
        console.error('加载题目时出错:', error)
      }
    },
    
    async saveAnswer(questionId, answer) {
      if (answer === null || answer === undefined) {
        answer = '';
      }
      
      this.userAnswers[questionId] = answer;
      
      try {
        await api.post('/api/exams/save-answer', null, {
          params: {
            session_id: this.examSession.id,
            question_id: questionId,
            answer: answer
          }
        });
      } catch (error) {
        console.error('保存答案时出错:', error);
      }
    },
    
    startExamTimer() {
      this.timer = setInterval(() => {
        this.remainingTime--
        
        if (this.remainingTime <= 0) {
          this.submitExam()
        }
      }, 1000)
    },
    
    formatTime(timeValue) {
      if (typeof timeValue === 'number') {
        const hours = Math.floor(timeValue / 3600)
        const minutes = Math.floor((timeValue % 3600) / 60)
        const secs = timeValue % 60
        return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
      }
      
      if (!timeValue) return ''
      
      try {
        let date
        if (typeof timeValue === 'string' && timeValue.includes('T')) {
          date = new Date(timeValue)
        } else if (typeof timeValue === 'string' || timeValue instanceof Date) {
          date = new Date(timeValue)
        } else {
          return ''
        }
        
        if (isNaN(date.getTime())) {
          return ''
        }
        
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
        return ''
      }
    },
    
    async requestRetake() {
      if (!this.examResult || this.examResult.is_pass) {
        return
      }
      
      this.retakeLoading = true
      
      try {
        const response = await api.post('/api/exams/retake', {
          original_session_id: this.examResult.id,
          exam_type: this.examType,
          exam_category_id: this.selectedExamCategoryId
        })
        
        if (response.data.session_id) {
          this.examSession = { id: response.data.session_id }
          await this.loadQuestions()
          this.examFinished = false
          this.examStarted = true
          this.retakeLoading = false
          this.remainingTime = 7200
          this.userAnswers = {}
          this.startExamTimer()
          alert('补考开始，请认真答题！')
        }
      } catch (error) {
        console.error('申请补考时出错:', error)
        alert(error.response?.data?.detail || '申请补考失败')
      } finally {
        this.retakeLoading = false
      }
    },
    
    viewResults() {
      if (this.$route.path.includes('/admin')) {
        this.$router.push('/admin/results')
      } else {
        this.$router.push('/user/results')
      }
    },
    
    restartExam() {
      this.resetExamState()
    },
    
    goBack() {
      if (this.$route.path.includes('/admin')) {
        this.$router.push('/admin/system-info')
      } else {
        this.$router.push('/user/system-info')
      }
    }
  }
}
</script>

<style scoped>
.exam-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.exam-title {
  color: #2c3e50;
  margin-bottom: 30px;
  font-weight: 600;
}

/* 开始考试卡片 */
.exam-start-card .card {
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.form-select-lg {
  padding: 12px 16px;
  font-size: 16px;
}

.selection-preview {
  border-left: 4px solid #3498db;
  background-color: #f8fafc;
}

.form-text {
  color: #6c757d;
  font-size: 0.875rem;
}

/* 考试头部 */
.exam-type-badge {
  background-color: #3498db;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  font-weight: 600;
  margin-right: 8px;
}

.category-badge {
  background-color: #2ecc71;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  font-weight: 600;
  margin-right: 8px;
}

.type-badge {
  background-color: #9b59b6;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  font-weight: 600;
}

.exam-controls .time-display {
  font-family: 'Courier New', monospace;
  font-size: 16px;
}

/* 进度条 */
.progress-bar {
  background-color: #3498db;
  transition: width 0.3s ease;
}

/* 题目卡片 */
.question-text {
  color: #2c3e50;
  line-height: 1.6;
}

.choice-options .form-check-input {
  width: 20px;
  height: 20px;
  margin-top: 0.3em;
}

.choice-options .form-check-label {
  margin-left: 10px;
  cursor: pointer;
}

/* 结果卡片 */
.result-card .card {
  border-radius: 12px;
  border: 1px solid #e0e0e0;
}

.score-display {
  color: inherit;
}

.info-item {
  transition: all 0.2s;
}

.info-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.05);
}

/* 操作按钮 */
.action-buttons .btn {
  min-width: 160px;
  border-radius: 8px;
  padding: 10px 20px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .exam-header {
    flex-direction: column;
  }
  
  .exam-controls {
    width: 100%;
    margin-top: 15px;
  }
  
  .action-buttons .btn {
    width: 100%;
    margin-bottom: 10px;
    margin-right: 0 !important;
  }
  
  .info-item {
    margin-bottom: 10px;
  }
}
</style>