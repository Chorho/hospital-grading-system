<template>
  <div class="overview">
    <h3>考核概览</h3>
    
    <!-- 筛选条件 -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-3">
            <label for="examCategoryFilter" class="form-label">考试类别</label>
            <select class="form-select" id="examCategoryFilter" v-model="filters.exam_category_id" @change="loadOverviewData">
              <option value="">全部类别</option>
              <option v-for="category in examCategories" :key="category.id" :value="category.id">
                {{ category.name }}
              </option>
            </select>
          </div>
          
          <div class="col-md-3">
            <label for="examTypeFilter" class="form-label">考试类型</label>
            <select class="form-select" id="examTypeFilter" v-model="filters.exam_type" @change="loadOverviewData">
              <option value="">全部类型</option>
              <option value="test">模拟测试</option>
              <option value="training">培训考核</option>
            </select>
          </div>
          
          <!-- 开始日期 - 使用原生日期输入框 -->
          <div class="col-md-3">
            <label for="startDateFilter" class="form-label">开始时间</label>
            <input 
              type="date" 
              class="form-control" 
              id="startDateFilter" 
              v-model="filters.start_date"
              @change="handleDateChange"
            >
          </div>
          
          <!-- 结束日期 - 使用原生日期输入框 -->
          <div class="col-md-3">
            <label for="endDateFilter" class="form-label">结束时间</label>
            <input 
              type="date" 
              class="form-control" 
              id="endDateFilter" 
              v-model="filters.end_date"
              @change="handleDateChange"
            >
          </div>
          
          <div class="col-md-12 d-flex gap-2 mt-2">
            <button class="btn btn-primary" @click="loadOverviewData">
              <i class="bi bi-search"></i> 查询
            </button>
            <button class="btn btn-secondary" @click="resetFilters">
              <i class="bi bi-arrow-clockwise"></i> 重置
            </button>
            <button class="btn btn-success" @click="exportReport">
              <i class="bi bi-file-earmark-pdf"></i> 导出报告
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 考试数据概览 -->
    <div class="row mb-4">
      <div class="col-md-3">
        <div class="card stat-card bg-primary text-white">
          <div class="card-body text-center">
            <div class="stat-icon">📊</div>
            <h5 class="card-title">总考试次数</h5>
            <h2 class="mb-0">{{ stats.totalExams || 0 }}</h2>
            <div class="mt-2">
              <small>模拟测试: {{ stats.testCount || 0 }}</small><br>
              <small>培训考核: {{ stats.trainingCount || 0 }}</small>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card bg-success text-white">
          <div class="card-body text-center">
            <div class="stat-icon">✅</div>
            <h5 class="card-title">总合格率</h5>
            <h2 class="mb-0">{{ stats.totalPassRate || 0 }}%</h2>
            <div class="mt-2">
              <small>首次合格率: {{ stats.firstTimePassRate || 0 }}%</small><br>
              <small>补考合格率: {{ stats.retakePassRate || 0 }}%</small>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card bg-warning text-dark">
          <div class="card-body text-center">
            <div class="stat-icon">🔄</div>
            <h5 class="card-title">补考情况</h5>
            <h2 class="mb-0">{{ stats.retakeRate || 0 }}%</h2>
            <div class="mt-2">
              <small>补考次数: {{ stats.retakeExams || 0 }}</small><br>
              <small>平均分数: {{ stats.averageScore || 0 }}</small>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card bg-info text-white">
          <div class="card-body text-center">
            <div class="stat-icon">👥</div>
            <h5 class="card-title">用户统计</h5>
            <h2 class="mb-0">{{ activeUsers || 0 }}</h2>
            <div class="mt-2">
              <small>总用户数: {{ totalUsers || 0 }}</small><br>
              <small>考试参与率: {{ stats.participationRate || 0 }}%</small>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="row mb-4">
      <div class="col-md-6">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">分数分布</h5>
          </div>
          <div class="card-body">
            <div ref="scoreChart" style="height: 300px;"></div>
          </div>
        </div>
      </div>
      
      <div class="col-md-6">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">考试类别分布</h5>
          </div>
          <div class="card-body">
            <div ref="categoryChart" style="height: 300px;"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">考试类型分布</h5>
          </div>
          <div class="card-body">
            <div ref="typeChart" style="height: 300px;"></div>
          </div>
        </div>
      </div>
      
      <div class="col-md-8">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">考试趋势</h5>
          </div>
          <div class="card-body">
            <div ref="trendChart" style="height: 350px;"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-6">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">考试类别合格率对比</h5>
          </div>
          <div class="card-body">
            <div ref="passRateChart" style="height: 350px;"></div>
          </div>
        </div>
      </div>
      
      <div class="col-md-6">
        <div class="card chart-card">
          <div class="card-header">
            <h5 class="card-title mb-0">用户表现TOP10</h5>
          </div>
          <div class="card-body">
            <div ref="userChart" style="height: 350px;"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 题库统计 -->
    <div class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="card-title mb-0">题库统计</h5>
        <button class="btn btn-sm btn-outline-primary" @click="refreshQuestionStats">
          <i class="bi bi-arrow-clockwise"></i> 刷新
        </button>
      </div>
      <div class="card-body">
        <div v-if="questionStats.length > 0" class="table-responsive">
          <table class="table table-striped">
            <thead>
              <tr>
                <th>题库类型</th>
                <th>考试类别</th>
                <th>试卷类型</th>
                <th>题目数量</th>
                <th>选择题</th>
                <th>填空题</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="stat in questionStats" :key="stat.question_bank + stat.paper_type + stat.exam_category_id">
                <td>
                  <span class="badge" :class="stat.question_bank === 'test' ? 'bg-info' : 'bg-warning'">
                    {{ stat.question_bank === 'test' ? '模拟测试' : '培训考核' }}
                  </span>
                </td>
                <td>{{ stat.exam_category_name || '未分类' }}</td>
                <td>{{ stat.paper_type }}卷</td>
                <td>
                  <span class="badge bg-secondary">{{ stat.question_count }}</span>
                </td>
                <td>{{ stat.choice_count || 0 }}</td>
                <td>{{ stat.fill_blank_count || 0 }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="text-center text-muted">
          <p>暂无统计数据</p>
        </div>
      </div>
    </div>

    <!-- 最近考试记录 -->
    <div class="card">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="card-title mb-0">最近考试记录</h5>
        <span class="text-muted small">最近20条记录</span>
      </div>
      <div class="card-body">
        <div v-if="recentExams.length > 0" class="table-responsive">
          <table class="table table-striped">
            <thead>
              <tr>
                <th>用户</th>
                <th>考试类型</th>
                <th>考试类别</th>
                <th>试卷</th>
                <th>分数</th>
                <th>结果</th>
                <th>是否补考</th>
                <th>时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="exam in recentExams" :key="exam.session_id">
                <td>{{ exam.username }}</td>
                <td>
                  <span class="badge" :class="exam.exam_type === 'test' ? 'bg-info' : 'bg-warning'">
                    {{ exam.exam_type === 'test' ? '模拟测试' : '培训考核' }}
                  </span>
                </td>
                <td>
                  <span v-if="exam.exam_category_name" class="badge bg-secondary">
                    {{ exam.exam_category_name }}
                  </span>
                  <span v-else class="text-muted">-</span>
                </td>
                <td>{{ exam.paper_type }}卷</td>
                <td>
                  <span :class="exam.total_score >= 60 ? 'text-success fw-bold' : 'text-danger fw-bold'">
                    {{ exam.total_score }}分
                  </span>
                </td>
                <td>
                  <span v-if="exam.is_pass" class="badge bg-success">合格</span>
                  <span v-else class="badge bg-danger">不合格</span>
                </td>
                <td>
                  <span v-if="exam.is_retake" class="badge bg-warning">是</span>
                  <span v-else class="badge bg-secondary">否</span>
                </td>
                <td>{{ formatTime(exam.end_time) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="text-center text-muted">
          <p>暂无考试记录</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../services/api'
import * as echarts from 'echarts'
import html2pdf from 'html2pdf.js'

export default {
  name: 'Overview',
  data() {
    const now = new Date()
    const oneWeekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
    
    // 格式化日期为 YYYY-MM-DD（原生日期输入框需要的格式）
    const formatDate = (date) => {
      const year = date.getFullYear()
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      return `${year}-${month}-${day}`
    }
    
    return {
      stats: {},
      questionStats: [],
      userStats: [],
      recentExams: [],
      examCategories: [],
      chartData: {},
      activeUsers: 0,
      totalUsers: 0,
      loading: false,
      charts: {},
      chartsInitialized: false,
      
      filters: {
        exam_category_id: '',
        exam_type: '',
        start_date: formatDate(oneWeekAgo),
        end_date: formatDate(now)
      }
    }
  },
  async mounted() {
    await this.loadExamCategories()
    await this.loadOverviewData()
  },
  beforeUnmount() {
    Object.values(this.charts).forEach(chart => {
      if (chart) {
        chart.dispose()
      }
    })
  },
  methods: {
    handleDateChange() {
      // 验证日期范围
      if (this.filters.start_date && this.filters.end_date) {
        const startDate = new Date(this.filters.start_date)
        const endDate = new Date(this.filters.end_date)
        
        if (startDate > endDate) {
          // 如果开始日期晚于结束日期，交换它们
          const temp = this.filters.start_date
          this.filters.start_date = this.filters.end_date
          this.filters.end_date = temp
        }
      }
      
      // 延迟一点再加载数据，避免频繁请求
      clearTimeout(this.dateChangeTimer)
      this.dateChangeTimer = setTimeout(() => {
        this.loadOverviewData()
      }, 500)
    },
    
    async loadExamCategories() {
      try {
        const response = await api.get('/api/exams/categories', {
          params: { is_active: true }
        })
        this.examCategories = response.data
      } catch (error) {
        console.error('加载考试类别时出错:', error)
      }
    },

    async loadOverviewData() {
      this.loading = true
      try {
        await Promise.all([
          this.loadChartData(),
          this.loadStats(),
          this.loadQuestionStats(),
          this.loadUserStats(),
          this.loadRecentExams(),
          this.loadUserStatsCount()
        ])
        
        this.$nextTick(() => {
          this.initCharts()
          this.renderCharts()
        })
      } catch (error) {
        console.error('加载概览数据时出错:', error)
      } finally {
        this.loading = false
      }
    },

    async loadChartData() {
      try {
        const params = {}
        if (this.filters.exam_category_id) params.exam_category_id = this.filters.exam_category_id
        if (this.filters.exam_type) params.exam_type = this.filters.exam_type
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        
        const response = await api.get('/api/exams/chart-data', { params })
        this.chartData = response.data
      } catch (error) {
        console.error('加载图表数据时出错:', error)
        this.chartData = {
          score_distribution: {
            score_ranges: ["0-59", "60-69", "70-79", "80-89", "90-100"],
            counts: [0, 0, 0, 0, 0]
          },
          exam_trend: {
            dates: [],
            exam_counts: [],
            average_scores: []
          },
          user_performance: [],
          exam_type_distribution: {
            labels: ["模拟测试", "培训考核"],
            data: [0, 0]
          },
          exam_category_distribution: {
            labels: [],
            counts: [],
            pass_rates: []
          }
        }
      }
    },

    async loadStats() {
      try {
        const params = {}
        if (this.filters.exam_category_id) params.exam_category_id = this.filters.exam_category_id
        if (this.filters.exam_type) params.exam_type = this.filters.exam_type
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        
        const response = await api.get('/api/exams/user-results', { params })
        const sessions = response.data.results || response.data
        
        const totalExams = sessions.length
        const testCount = sessions.filter(s => s.exam_type === 'test').length
        const trainingCount = sessions.filter(s => s.exam_type === 'training').length
        const retakeExams = sessions.filter(s => s.is_retake).length
        const passExams = sessions.filter(s => s.is_pass).length
        const firstTimeExams = sessions.filter(s => !s.is_retake)
        const firstTimePassExams = firstTimeExams.filter(s => s.is_pass)
        const retakePassExams = sessions.filter(s => s.is_retake && s.is_pass)
        
        const totalScore = sessions.reduce((sum, session) => sum + (session.total_score || 0), 0)
        const averageScore = totalExams ? Math.round(totalScore / totalExams) : 0
        
        this.stats = {
          totalExams,
          testCount,
          trainingCount,
          retakeExams,
          totalPassRate: totalExams ? Math.round((passExams / totalExams) * 100) : 0,
          firstTimePassRate: firstTimeExams.length ? Math.round((firstTimePassExams.length / firstTimeExams.length) * 100) : 0,
          retakePassRate: retakeExams ? Math.round((retakePassExams.length / retakeExams) * 100) : 0,
          retakeRate: totalExams ? Math.round((retakeExams / totalExams) * 100) : 0,
          averageScore,
          participationRate: 0
        }
      } catch (error) {
        console.error('加载统计时出错:', error)
      }
    },

    async loadQuestionStats() {
      try {
        const response = await api.get('/api/questions/stats')
        this.questionStats = response.data
        
        const detailedStats = []
        for (const stat of this.questionStats) {
          const params = {
            question_bank: stat.question_bank,
            paper_type: stat.paper_type,
            limit: 1000
          }
          
          if (stat.exam_category_id) {
            params.exam_category_id = stat.exam_category_id
          }
          
          try {
            const detailResponse = await api.get('/api/questions', { params })
            const questions = detailResponse.data
            const choiceCount = questions.filter(q => q.question_type === 'choice').length
            const fillBlankCount = questions.filter(q => q.question_type === 'fill_blank').length
            
            detailedStats.push({
              ...stat,
              choice_count: choiceCount,
              fill_blank_count: fillBlankCount
            })
          } catch (error) {
            console.warn(`加载题库详情时出错: ${stat.question_bank}/${stat.paper_type}`, error)
            detailedStats.push({
              ...stat,
              choice_count: stat.choice_count || 0,
              fill_blank_count: stat.fill_blank_count || 0
            })
          }
        }
        
        this.questionStats = detailedStats
      } catch (error) {
        console.error('加载题库统计时出错:', error)
        this.questionStats = []
      }
    },

    async loadUserStats() {
      try {
        const params = {}
        if (this.filters.exam_category_id) params.exam_category_id = this.filters.exam_category_id
        if (this.filters.exam_type) params.exam_type = this.filters.exam_type
        
        const response = await api.get('/api/exams/user-results', { params })
        const sessions = response.data.results || response.data
        
        const userMap = {}
        sessions.forEach(session => {
          if (!userMap[session.user_id]) {
            userMap[session.user_id] = {
              user_id: session.user_id,
              username: session.username,
              exam_count: 0,
              total_score: 0,
              pass_count: 0
            }
          }
          userMap[session.user_id].exam_count++
          userMap[session.user_id].total_score += session.total_score
          if (session.is_pass) {
            userMap[session.user_id].pass_count++
          }
        })
        
        this.userStats = Object.values(userMap).map(user => ({
          ...user,
          average_score: user.exam_count ? Math.round(user.total_score / user.exam_count * 10) / 10 : 0
        })).sort((a, b) => b.exam_count - a.exam_count)
        
      } catch (error) {
        console.error('加载用户统计时出错:', error)
      }
    },

    async loadRecentExams() {
      try {
        const params = {
          limit: 20,
          page: 1
        }
        if (this.filters.exam_category_id) params.exam_category_id = this.filters.exam_category_id
        if (this.filters.exam_type) params.exam_type = this.filters.exam_type
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        
        const response = await api.get('/api/exams/user-results', { params })
        this.recentExams = response.data.results || response.data
      } catch (error) {
        console.error('加载最近考试时出错:', error)
      }
    },

    async loadUserStatsCount() {
      try {
        const response = await api.get('/api/users')
        const users = response.data
        this.totalUsers = users.length
        this.activeUsers = users.filter(user => user.is_active).length
        
        if (this.totalUsers > 0) {
          const userStats = this.userStats || []
          const participatedUsers = userStats.length
          this.stats.participationRate = Math.round((participatedUsers / this.totalUsers) * 100)
        }
      } catch (error) {
        console.error('加载用户统计时出错:', error)
      }
    },

    async refreshQuestionStats() {
      await this.loadQuestionStats()
    },

    resetFilters() {
      const now = new Date()
      const oneWeekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
      
      const formatDate = (date) => {
        const year = date.getFullYear()
        const month = (date.getMonth() + 1).toString().padStart(2, '0')
        const day = date.getDate().toString().padStart(2, '0')
        return `${year}-${month}-${day}`
      }
      
      this.filters = {
        exam_category_id: '',
        exam_type: '',
        start_date: formatDate(oneWeekAgo),
        end_date: formatDate(now)
      }
      this.loadOverviewData()
    },

    initCharts() {
      if (!this.$refs.scoreChart || !this.$refs.typeChart) return
      
      try {
        this.charts.scoreChart = echarts.init(this.$refs.scoreChart)
        this.charts.typeChart = echarts.init(this.$refs.typeChart)
        this.charts.trendChart = echarts.init(this.$refs.trendChart)
        this.charts.categoryChart = echarts.init(this.$refs.categoryChart)
        this.charts.passRateChart = echarts.init(this.$refs.passRateChart)
        this.charts.userChart = echarts.init(this.$refs.userChart)
        this.chartsInitialized = true
      } catch (error) {
        console.error('初始化图表时出错:', error)
      }
    },

    renderCharts() {
      if (!this.chartsInitialized) return
      
      try {
        if (this.charts.scoreChart) {
          this.charts.scoreChart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
            xAxis: { type: 'category', data: this.chartData.score_distribution?.score_ranges || [] },
            yAxis: { type: 'value' },
            series: [{
              name: '人数',
              data: this.chartData.score_distribution?.counts || [],
              type: 'bar',
              itemStyle: { color: '#0d6efd' }
            }]
          })
        }

        if (this.charts.typeChart) {
          this.charts.typeChart.setOption({
            tooltip: { trigger: 'item', formatter: '{a} <br/>{b}: {c} ({d}%)' },
            legend: { orient: 'vertical', left: 'left' },
            series: [{
              name: '考试类型',
              type: 'pie',
              radius: ['40%', '70%'],
              itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
              label: { show: false },
              emphasis: { label: { show: true, fontSize: 16, fontWeight: 'bold' } },
              labelLine: { show: false },
              data: [
                { value: this.chartData.exam_type_distribution?.data?.[0] || 0, name: '模拟测试', itemStyle: { color: '#0d6efd' } },
                { value: this.chartData.exam_type_distribution?.data?.[1] || 0, name: '培训考核', itemStyle: { color: '#198754' } }
              ]
            }]
          })
        }

        if (this.charts.trendChart && this.chartData.exam_trend) {
          this.charts.trendChart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
            grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
            xAxis: { type: 'category', boundaryGap: false, data: this.chartData.exam_trend.dates || [] },
            yAxis: [
              { type: 'value', name: '考试次数', position: 'left' },
              { type: 'value', name: '平均分', position: 'right', max: 100, min: 0 }
            ],
            series: [
              {
                name: '考试次数',
                type: 'line',
                yAxisIndex: 0,
                data: this.chartData.exam_trend.exam_counts || [],
                smooth: true,
                itemStyle: { color: '#0d6efd' },
                lineStyle: { width: 3 }
              },
              {
                name: '平均分',
                type: 'line',
                yAxisIndex: 1,
                data: this.chartData.exam_trend.average_scores || [],
                smooth: true,
                itemStyle: { color: '#198754' },
                lineStyle: { width: 3 }
              }
            ]
          })
        }

      } catch (error) {
        console.error('渲染图表时出错:', error)
      }
    },

    async exportReport() {
      const content = document.createElement('div')
      content.style.padding = '20px'
      
      const now = new Date().toLocaleString('zh-CN')
      
      let filterInfo = '全部数据'
      if (this.filters.exam_category_id || this.filters.exam_type || this.filters.start_date || this.filters.end_date) {
        filterInfo = '筛选条件：'
        if (this.filters.exam_category_id) {
          const category = this.examCategories.find(c => c.id === parseInt(this.filters.exam_category_id))
          filterInfo += ` 考试类别: ${category ? category.name : '未知'};`
        }
        if (this.filters.exam_type) {
          filterInfo += ` 考试类型: ${this.filters.exam_type === 'test' ? '模拟测试' : '培训考核'};`
        }
        if (this.filters.start_date) filterInfo += ` 开始时间: ${this.filters.start_date};`
        if (this.filters.end_date) filterInfo += ` 结束时间: ${this.filters.end_date};`
      }
      
      content.innerHTML = `
        <div style="text-align: center; margin-bottom: 30px;">
          <h2>考核系统分析报告</h2>
          <p>生成时间: ${now}</p>
          <p style="color: #666; font-size: 14px; margin-top: 10px;">${filterInfo}</p>
        </div>
        
        <div style="margin-bottom: 30px;">
          <h3>一、统计概览</h3>
          <table style="width: 100%; border-collapse: collapse; margin-top: 15px;">
            <tr>
              <td style="border: 1px solid #ddd; padding: 10px;"><strong>总考试次数</strong></td>
              <td style="border: 1px solid #ddd; padding: 10px;">${this.stats.totalExams || 0}</td>
              <td style="border: 1px solid #ddd; padding: 10px;"><strong>总合格率</strong></td>
              <td style="border: 1px solid #ddd; padding: 10px;">${this.stats.totalPassRate || 0}%</td>
            </tr>
          </table>
        </div>
      `
      
      const opt = {
        margin: 1,
        filename: `考核系统分析报告_${new Date().toISOString().split('T')[0]}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
      }
      
      try {
        html2pdf().set(opt).from(content).save()
      } catch (error) {
        console.error('导出PDF时出错:', error)
        alert('导出PDF时出错，请重试')
      }
    },

    formatTime(timeString) {
      if (!timeString) return '-'
      try {
        const date = new Date(timeString)
        if (isNaN(date.getTime())) return '-'
        return date.toLocaleString('zh-CN', {
          year: 'numeric', month: '2-digit', day: '2-digit',
          hour: '2-digit', minute: '2-digit', hour12: false
        })
      } catch (error) {
        return '-'
      }
    }
  }
}
</script>

<style scoped>
.overview {
  padding: 20px;
}

.card {
  margin-bottom: 20px;
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  border-radius: 12px;
}

.stat-card {
  border-radius: 15px;
  height: 100%;
}

.stat-card .card-body {
  padding: 20px;
}

.stat-icon {
  font-size: 2.5em;
  margin-bottom: 10px;
  opacity: 0.8;
}

.stat-card .card-title {
  font-size: 0.9em;
  opacity: 0.9;
  margin-bottom: 10px;
}

.stat-card h2 {
  font-size: 2.2em;
  font-weight: bold;
  margin: 10px 0;
}

.chart-card {
  border-radius: 12px;
  overflow: hidden;
  height: 100%;
}

.chart-card .card-header {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  border: none;
  padding: 15px 20px;
}

.chart-card .card-header h5 {
  margin: 0;
  font-weight: 600;
}

.chart-card .card-body {
  padding: 20px;
}

.badge {
  font-size: 0.75em;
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
  border-color: #f1f3f4;
}

/* 原生日期输入框样式 */
input[type="date"] {
  padding: 8px 12px;
  border: 1px solid #ced4da;
  border-radius: 4px;
  background-color: white;
  cursor: pointer;
}

input[type="date"]:focus {
  border-color: #86b7fe;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
  outline: none;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .overview {
    padding: 10px;
  }
  
  .stat-card .card-body {
    padding: 15px;
  }
  
  .stat-icon {
    font-size: 2em;
  }
  
  .stat-card h2 {
    font-size: 1.8em;
  }
  
  .chart-card .card-body {
    padding: 15px;
  }
}
</style>