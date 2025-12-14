<template>
  <div class="flow-exam-container">
    <!-- 考试开始前 -->
    <div v-if="!examStarted" class="exam-start">
      <!-- 类似原有的开始界面，但根据流程配置来选择 -->
    </div>
    
    <!-- 考试进行中 -->
    <div v-else-if="!examFinished" class="exam-in-progress">
      <!-- 步骤导航 -->
      <div class="step-navigation">
        <div v-for="step in totalSteps" :key="step" 
             :class="['step-dot', { active: step === currentStep, completed: step < currentStep }]"
             @click="goToStep(step)">
          {{ step }}
        </div>
      </div>
      
      <!-- 步骤内容 -->
      <div class="step-content">
        <!-- 封面页 -->
        <div v-if="currentStepData.step_type === 'cover'" class="cover-page">
          <div v-if="currentStepData.step_content" v-html="currentStepData.step_content"></div>
          <div v-else>
            <h2>考试封面</h2>
            <p>考试名称: {{ flowConfig.name }}</p>
            <p>考试类别: {{ examCategoryName }}</p>
            <p>题库类型: {{ examTypeName }}</p>
          </div>
        </div>
        
        <!-- 信息页 -->
        <div v-else-if="currentStepData.step_type === 'info'" class="info-page">
          <div v-if="currentStepData.step_content" v-html="currentStepData.step_content"></div>
          <div v-else>
            <h3>信息页面</h3>
          </div>
        </div>
        
        <!-- 试题页 -->
        <div v-else-if="currentStepData.step_type === 'question'" class="question-page">
          <div v-for="question in currentQuestions" :key="question.id" class="question-item">
            <p class="question-text">{{ question.question_text }}</p>
            
            <!-- 选择题 -->
            <div v-if="question.question_type === 'choice'" class="choice-options">
              <div v-for="(optionText, optionKey) in question.options" :key="optionKey">
                <input type="radio" :name="'q_' + question.id" 
                       :value="optionKey" v-model="userAnswers[question.id]">
                <label>{{ optionKey }}. {{ optionText }}</label>
              </div>
            </div>
            
            <!-- 填空题 -->
            <div v-else class="fill-blank">
              <input type="text" v-model="userAnswers[question.id]" 
                     :placeholder="question.accept_range ? `请输入数字 (范围: ${question.range_min}-${question.range_max})` : '请输入答案'">
              <div v-if="question.accept_range" class="range-hint">
                接受范围: {{ question.range_min }} - {{ question.range_max }}
              </div>
            </div>
            
            <div class="score-info">
              <span class="badge" :class="question.is_zero_score ? 'bg-secondary' : 'bg-warning'">
                {{ question.is_zero_score ? '0分题' : `${question.score}分` }}
              </span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 导航按钮 -->
      <div class="navigation-buttons">
        <button v-if="currentStep > 1" @click="goToPreviousStep">上一步</button>
        <button v-else @click="cancelExam">取消考试</button>
        
        <button v-if="currentStep < totalSteps" @click="goToNextStep" :disabled="!canProceed">
          {{ currentStepData.step_type === 'question' ? '保存并继续' : '下一步' }}
        </button>
        <button v-else @click="submitExam" :disabled="!canProceed">提交考试</button>
      </div>
    </div>
    
    <!-- 考试完成 -->
    <div v-else class="exam-finished">
      <!-- 显示考试结果 -->
    </div>
  </div>
</template>

<script>
import api from '../services/api'

export default {
  name: 'FlowExam',
  props: {
    type: String // test 或 training
  },
  data() {
    return {
      examStarted: false,
      examFinished: false,
      currentStep: 1,
      totalSteps: 0,
      currentStepData: {},
      currentQuestions: [],
      userAnswers: {},
      flowConfig: {},
      examSession: null,
      examResult: null
    }
  },
  methods: {
    async startExam() {
      // 调用新的流程化考试API
      const response = await api.post('/api/flow-exams/start', {
        exam_type: this.type,
        exam_category_id: this.selectedCategoryId,
        question_type_id: this.selectedQuestionTypeId
      })
      
      this.examSession = response.data
      this.examStarted = true
      await this.loadCurrentStep()
    },
    
    async loadCurrentStep() {
      const response = await api.get(`/api/flow-exams/step/${this.examSession.session_id}`)
      const stepData = response.data
      
      this.currentStep = stepData.current_step
      this.totalSteps = stepData.total_steps
      this.currentStepData = stepData
      
      if (stepData.questions_data) {
        this.currentQuestions = stepData.questions_data.questions
      }
    },
    
    async goToNextStep() {
      if (this.currentStepData.step_type === 'question') {
        // 保存答案
        await api.post(`/api/flow-exams/save-answer/${this.examSession.session_id}`, {
          step_order: this.currentStep,
          answers: this.userAnswers
        })
        
        // 清空当前答案
        this.userAnswers = {}
      }
      
      const response = await api.post(`/api/flow-exams/next-step/${this.examSession.session_id}`)
      
      if (response.data.current_step) {
        // 还有下一步
        this.currentStep = response.data.current_step
        this.currentStepData = response.data
        
        if (response.data.questions_data) {
          this.currentQuestions = response.data.questions_data.questions
        }
      } else {
        // 考试结束
        this.examResult = response.data
        this.examFinished = true
      }
    },
    
    submitExam() {
      // 提交考试
      api.post(`/api/flow-exams/submit/${this.examSession.session_id}`, {
        answers: this.userAnswers
      }).then(response => {
        this.examResult = response.data
        this.examFinished = true
      })
    }
  }
}
</script>