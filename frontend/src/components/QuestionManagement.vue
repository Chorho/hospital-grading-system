<template>
  <div class="question-management">
    <h3>题库管理</h3>
    
    <!-- 筛选条件 -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <!-- 题库类型筛选 -->
          <div class="col-md-4">
            <label for="questionBank" class="form-label">题库类型</label>
            <select class="form-select" id="questionBank" v-model="filters.questionBank" @change="loadQuestions">
              <option value="">全部题库</option>
              <option value="test">模拟测试</option>
              <option value="training">培训考核</option>
            </select>
          </div>
          
          <!-- 试卷类型筛选 -->
          <div class="col-md-4">
            <label for="paperType" class="form-label">试卷类型</label>
            <select class="form-select" id="paperType" v-model="filters.paperType" @change="loadQuestions">
              <option value="">全部试卷</option>
              <option v-for="paper in paperTypes" :key="paper" :value="paper">{{ paper }}卷</option>
            </select>
          </div>
          
          <!-- 考试类别筛选 -->
          <div class="col-md-4">
            <label for="examCategory" class="form-label">考试类别</label>
            <select class="form-select" id="examCategory" v-model="filters.examCategoryId" @change="loadQuestions">
              <option value="">全部类别</option>
              <option v-for="category in examCategories" :key="category.id" :value="category.id">
                {{ category.name }}
              </option>
            </select>
          </div>
          
          <!-- 操作按钮 -->
          <div class="col-md-12 d-flex gap-2 align-items-end">
            <button class="btn btn-primary" @click="loadQuestions">
              <i class="bi bi-search"></i> 查询
            </button>
            <button class="btn btn-secondary" @click="resetFilters">
              <i class="bi bi-arrow-clockwise"></i> 重置
            </button>
            <button class="btn btn-success" @click="showAddModal">
              <i class="bi bi-plus-circle"></i> 添加题目
            </button>
            <button class="btn btn-info" @click="showImportModal">
              <i class="bi bi-upload"></i> 导入题目
            </button>
            <button class="btn btn-warning" @click="exportQuestions">
              <i class="bi bi-download"></i> 导出题库
            </button>
            <button class="btn btn-purple" @click="showFlowManagement">
              <i class="bi bi-diagram-3"></i> 考试流程配置
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row">
          <div class="col-md-3 text-center">
            <div class="stat-item">
              <h5 class="text-primary">{{ totalQuestions }}</h5>
              <small class="text-muted">总题目数</small>
            </div>
          </div>
          <div class="col-md-3 text-center">
            <div class="stat-item">
              <h5 class="text-warning">{{ testQuestionCount }}</h5>
              <small class="text-muted">模拟测试题</small>
            </div>
          </div>
          <div class="col-md-3 text-center">
            <div class="stat-item">
              <h5 class="text-danger">{{ trainingQuestionCount }}</h5>
              <small class="text-muted">培训考核题</small>
            </div>
          </div>
          <div class="col-md-3 text-center">
            <div class="stat-item">
              <h5 class="text-secondary">{{ uniqueCategories }}</h5>
              <small class="text-muted">考试类别数</small>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="text-center">
      <div class="spinner-border" role="status">
        <span class="visually-hidden">加载中...</span>
      </div>
    </div>

    <!-- 题目表格 -->
    <div v-else class="table-responsive">
      <table class="table table-striped">
        <thead>
          <tr>
            <th style="width: 60px;">ID</th>
            <th>题目内容</th>
            <th style="width: 100px;">题库</th>
            <th style="width: 80px;">试卷</th>
            <th style="width: 120px;">考试类别</th>
            <th style="width: 180px;">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="question in questions" :key="question.id">
            <td>{{ question.id }}</td>
            <td>
              <div class="question-text">
                {{ question.question_text.substring(0, 60) }}{{ question.question_text.length > 60 ? '...' : '' }}
              </div>
              <div v-if="question.explanation" class="text-muted small">
                解析: {{ question.explanation.substring(0, 30) }}{{ question.explanation.length > 30 ? '...' : '' }}
              </div>
            </td>
            <td>
              <span class="badge" :class="question.question_bank === 'test' ? 'bg-warning' : 'bg-danger'">
                {{ question.question_bank === 'test' ? '模拟测试' : '培训考核' }}
              </span>
            </td>
            <td>
              <span class="badge bg-secondary">{{ question.paper_type || '-' }}</span>
            </td>
            <td>
              <span v-if="question.exam_category_id" class="badge bg-dark">
                {{ getExamCategoryName(question.exam_category_id) }}
              </span>
              <span v-else class="text-muted">-</span>
            </td>
            <td>
              <button class="btn btn-sm btn-outline-primary me-2" @click="editQuestion(question)">
                <i class="bi bi-pencil me-1"></i>编辑
              </button>
              <button class="btn btn-sm btn-outline-danger" @click="deleteQuestion(question.id)">
                <i class="bi bi-trash me-1"></i>删除
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      
      <!-- 无数据提示 -->
      <div v-if="questions.length === 0" class="text-center text-muted py-4">
        <p>暂无题目数据</p>
        <button class="btn btn-primary" @click="showAddModal">添加第一个题目</button>
      </div>
    </div>

    <!-- 添加/编辑题目模态框 -->
    <div v-if="showModal" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditing ? '编辑题目' : '添加题目' }}</h5>
            <button type="button" class="btn-close" @click="hideModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitQuestion">
              <div class="row">
                <!-- 题库类型 -->
                <div class="col-md-6">
                  <div class="mb-3">
                    <label for="questionBankModal" class="form-label">题库类型 *</label>
                    <select class="form-select" id="questionBankModal" v-model="currentQuestion.question_bank" required>
                      <option value="">请选择题库类型</option>
                      <option value="test">模拟测试</option>
                      <option value="training">培训考核</option>
                    </select>
                  </div>
                </div>
                
                <!-- 试卷类型 -->
                <div class="col-md-6">
                  <div class="mb-3">
                    <label for="paperTypeModal" class="form-label">试卷类型 *</label>
                    <select class="form-select" id="paperTypeModal" v-model="currentQuestion.paper_type" required>
                      <option value="">请选择试卷类型</option>
                      <option v-for="paper in paperTypes" :key="paper" :value="paper">{{ paper }}卷</option>
                    </select>
                  </div>
                </div>
              </div>
              
              <div class="row">
                <!-- 考试类别 - 修改为必填 -->
                <div class="col-md-6">
                  <div class="mb-3">
                    <label for="examCategoryModal" class="form-label">考试类别 *</label>
                    <select class="form-select" id="examCategoryModal" v-model="currentQuestion.exam_category_id" required>
                      <option value="">请选择考试类别</option>
                      <option v-for="category in examCategories" :key="category.id" :value="category.id">
                        {{ category.name }}
                      </option>
                    </select>
                  </div>
                </div>
                
                <!-- 题目形式 -->
                <div class="col-md-6">
                  <div class="mb-3">
                    <label for="questionTypeModal" class="form-label">题目形式 *</label>
                    <select class="form-select" id="questionTypeModal" v-model="currentQuestion.question_type" required @change="handleQuestionTypeChange">
                      <option value="">请选择题目形式</option>
                      <option value="choice">选择题</option>
                      <option value="fill_blank">填空题</option>
                    </select>
                  </div>
                </div>
              </div>
              
              <!-- 题目内容 -->
              <div class="mb-3">
                <label for="questionText" class="form-label">题目内容 *</label>
                <textarea class="form-control" id="questionText" rows="3" v-model="currentQuestion.question_text" required placeholder="请输入题目内容..."></textarea>
              </div>
              
              <!-- 选择题选项 -->
              <div v-if="currentQuestion.question_type === 'choice'" class="mb-3">
                <label class="form-label">选项 *</label>
                <div v-for="(option, key) in currentQuestion.options" :key="key" class="input-group mb-2">
                  <span class="input-group-text" style="width: 40px;">{{ key }}</span>
                  <input type="text" class="form-control" v-model="currentQuestion.options[key]" required :placeholder="`请输入选项${key}的内容`">
                </div>
                
                <div class="mb-3">
                  <label for="correctAnswerChoice" class="form-label">正确答案 *</label>
                  <select class="form-select" id="correctAnswerChoice" v-model="currentQuestion.correct_answer" required>
                    <option value="">请选择正确答案</option>
                    <option v-for="key in Object.keys(currentQuestion.options)" :key="key" :value="key">{{ key }}</option>
                  </select>
                </div>
              </div>
              
              <!-- 填空题答案 -->
              <div v-else-if="currentQuestion.question_type === 'fill_blank'" class="mb-3">
                <label for="correctAnswerText" class="form-label">正确答案 *</label>
                <input type="text" class="form-control" id="correctAnswerText" v-model="currentQuestion.correct_answer" required placeholder="请输入正确答案">
                <small class="text-muted">注意：填空题答案应准确，系统会进行模糊匹配</small>
              </div>
              
              <!-- 题目解析 -->
              <div class="mb-3">
                <label for="explanation" class="form-label">题目解析</label>
                <textarea class="form-control" id="explanation" rows="2" v-model="currentQuestion.explanation" placeholder="可输入题目解析、知识点等..."></textarea>
              </div>
              
              <div class="alert alert-info">
                <small>
                  <strong>提示：</strong><br>
                  1. 带 * 号为必填项<br>
                  2. 选择题需填写所有选项<br>
                  3. 填空题答案应简洁准确<br>
                  4. 考试类别现在为必填项，用于分类管理
                </small>
              </div>
              
              <div class="text-end">
                <button type="button" class="btn btn-secondary me-2" @click="hideModal">取消</button>
                <button type="submit" class="btn btn-primary" :disabled="submitting">
                  <span v-if="submitting" class="spinner-border spinner-border-sm me-1"></span>
                  {{ isEditing ? '更新' : '添加' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Excel导入模态框 -->
    <div v-if="showImportModalFlag" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">导入题目</h5>
            <button type="button" class="btn-close" @click="hideImportModal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-4">
              <h6>第一步：下载模板</h6>
              <p class="text-muted">请先下载Excel模板文件，按照模板格式填写题目数据</p>
              <button class="btn btn-outline-primary" @click="downloadTemplate">
                <i class="bi bi-download"></i> 下载模板
              </button>
            </div>

            <div class="mb-4">
              <h6>第二步：选择导入参数</h6>
              <div class="row">
                <div class="col-md-6">
                  <label class="form-label">题库类型 *</label>
                  <select class="form-select" v-model="importData.question_bank" required>
                    <option value="">请选择题库类型</option>
                    <option value="test">模拟测试</option>
                    <option value="training">培训考核</option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label">试卷类型 *</label>
                  <select class="form-select" v-model="importData.paper_type" required>
                    <option value="">请选择试卷类型</option>
                    <option v-for="paper in paperTypes" :key="paper" :value="paper">{{ paper }}卷</option>
                  </select>
                </div>
              </div>
              <div class="row mt-3">
                <div class="col-md-6">
                  <label class="form-label">考试类别 *</label>
                  <select class="form-select" v-model="importData.exam_category_id" required>
                    <option value="">请选择考试类别</option>
                    <option v-for="category in examCategories" :key="category.id" :value="category.id">
                      {{ category.name }}
                    </option>
                  </select>
                </div>
              </div>
            </div>

            <div class="mb-4">
              <h6>第三步：选择Excel文件</h6>
              <div class="file-upload-area" @click="triggerFileInput" @drop="handleFileDrop" @dragover.prevent>
                <input 
                  type="file" 
                  ref="fileInput" 
                  @change="handleFileSelect" 
                  accept=".xlsx,.xls" 
                  style="display: none;"
                >
                <div class="file-upload-content" v-if="!selectedFile">
                  <i class="bi bi-cloud-upload" style="font-size: 2rem;"></i>
                  <p>点击选择文件或拖拽Excel文件到这里</p>
                  <small class="text-muted">支持 .xlsx, .xls 格式</small>
                </div>
                <div class="file-selected" v-else>
                  <i class="bi bi-file-earmark-excel text-success" style="font-size: 2rem;"></i>
                  <p>{{ selectedFile.name }}</p>
                  <small class="text-muted">文件大小: {{ (selectedFile.size / 1024).toFixed(2) }} KB</small>
                  <button class="btn btn-sm btn-outline-danger mt-2" @click.stop="removeFile">移除</button>
                </div>
              </div>
            </div>

            <div class="text-end">
              <button type="button" class="btn btn-secondary me-2" @click="hideImportModal">取消</button>
              <button 
                type="button" 
                class="btn btn-primary" 
                @click="importQuestions" 
                :disabled="!selectedFile || importing || !importData.question_bank || !importData.paper_type || !importData.exam_category_id"
              >
                <span v-if="importing" class="spinner-border spinner-border-sm me-1"></span>
                {{ importing ? '导入中...' : '开始导入' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 考试流程配置模态框 -->
    <div v-if="showFlowModal" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditingFlow ? '编辑考试流程' : '创建考试流程' }}</h5>
            <button type="button" class="btn-close" @click="hideFlowModal"></button>
          </div>
          <div class="modal-body">
            <div v-if="flowSteps.length === 0" class="alert alert-info">
              请添加考试步骤。考试将从第一个步骤开始，按顺序进行。
            </div>
            
            <div class="mb-4">
              <h6>基本信息</h6>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">流程名称 *</label>
                  <input type="text" class="form-control" v-model="currentFlow.name" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label">题库类型 *</label>
                  <select class="form-select" v-model="currentFlow.question_bank" required>
                    <option value="">请选择题库类型</option>
                    <option value="test">模拟测试</option>
                    <option value="training">培训考核</option>
                  </select>
                </div>
                <div class="col-md-12">
                  <label class="form-label">考试类别 *</label>
                  <select class="form-select" v-model="currentFlow.exam_category_id" required>
                    <option value="">请选择考试类别</option>
                    <option v-for="category in examCategories" :key="category.id" :value="category.id">
                      {{ category.name }}
                    </option>
                  </select>
                </div>
                <div class="col-md-12">
                  <label class="form-label">流程描述</label>
                  <textarea class="form-control" v-model="currentFlow.description" rows="2" placeholder="请输入流程描述"></textarea>
                </div>
              </div>
            </div>
            
            <!-- 流程步骤管理 -->
            <div class="mb-4">
              <div class="d-flex justify-content-between align-items-center mb-3">
                <h6>考试流程步骤</h6>
                <button type="button" class="btn btn-sm btn-primary" @click="addFlowStep">
                  <i class="bi bi-plus"></i> 添加步骤
                </button>
              </div>
              
              <div v-if="flowSteps.length > 0" class="table-responsive">
                <table class="table table-sm table-bordered">
                  <thead>
                    <tr>
                      <th style="width: 80px;">步骤</th>
                      <th style="width: 120px;">步骤类型</th>
                      <th>内容/配置</th>
                      <th style="width: 100px;">题目数量</th>
                      <th style="width: 100px;">0分题</th>
                      <th style="width: 120px;">操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(step, index) in flowSteps" :key="index">
                      <td class="text-center align-middle">{{ step.step_order }}</td>
                      <td>
                        <select class="form-select form-select-sm" v-model="step.step_type" @change="onStepTypeChange(step)">
                          <option value="cover">封面页</option>
                          <option value="info">信息页</option>
                          <option value="question">试题页</option>
                        </select>
                      </td>
                      <td>
                        <div v-if="step.step_type === 'cover' || step.step_type === 'info'">
                          <label class="form-label small">页面内容：</label>
                          <textarea class="form-control form-control-sm" v-model="step.step_content" rows="2" 
                            :placeholder="step.step_type === 'cover' ? '输入封面说明文字或图片路径' : '输入信息说明文字'"></textarea>
                          <small class="text-muted">支持HTML格式，图片路径可以是URL或相对路径</small>
                        </div>
                        <div v-else-if="step.step_type === 'question'">
                          <div class="row g-2">
                            <div class="col-6">
                              <label class="form-label small">试题类别：</label>
                              <select class="form-select form-select-sm" v-model="step.question_type_id">
                                <option value="">请选择试题类别</option>
                                <option v-for="type in availableQuestionTypes" :key="type.id" :value="type.id">
                                  {{ type.code }}卷
                                </option>
                              </select>
                            </div>
                            <div class="col-6">
                              <label class="form-label small">题目分值：</label>
                              <div class="form-check form-switch">
                                <input class="form-check-input" type="checkbox" v-model="step.is_zero_score" id="zeroScoreSwitch">
                                <label class="form-check-label" for="zeroScoreSwitch">是否为0分题</label>
                              </div>
                            </div>
                            <div v-if="currentFlow.question_bank === 'training'" class="col-12 mt-2">
                              <div class="form-check">
                                <input class="form-check-input" type="checkbox" v-model="step.accept_range" id="rangeSwitch">
                                <label class="form-check-label" for="rangeSwitch">接受范围答案</label>
                              </div>
                              <div v-if="step.accept_range" class="row g-2 mt-2">
                                <div class="col-6">
                                  <input type="number" class="form-control form-control-sm" v-model="step.range_min" placeholder="最小值">
                                </div>
                                <div class="col-6">
                                  <input type="number" class="form-control form-control-sm" v-model="step.range_max" placeholder="最大值">
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>
                      </td>
                      <td>
                        <input v-if="step.step_type === 'question'" type="number" class="form-control form-control-sm" 
                          v-model="step.question_count" min="1" max="100">
                        <span v-else class="text-muted">-</span>
                      </td>
                      <td class="text-center align-middle">
                        <span v-if="step.step_type === 'question'" class="badge" 
                          :class="step.is_zero_score ? 'bg-warning' : 'bg-success'">
                          {{ step.is_zero_score ? '是' : '否' }}
                        </span>
                        <span v-else class="text-muted">-</span>
                      </td>
                      <td class="text-center align-middle">
                        <div class="btn-group btn-group-sm">
                          <button class="btn btn-outline-secondary" @click="moveStepUp(index)" :disabled="index === 0">
                            <i class="bi bi-arrow-up"></i>
                          </button>
                          <button class="btn btn-outline-secondary" @click="moveStepDown(index)" :disabled="index === flowSteps.length - 1">
                            <i class="bi bi-arrow-down"></i>
                          </button>
                          <button class="btn btn-outline-danger" @click="removeFlowStep(index)">
                            <i class="bi bi-trash"></i>
                          </button>
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
                <div class="alert alert-warning small">
                  <i class="bi bi-info-circle me-1"></i>
                  提示：考试将按步骤顺序进行，用户完成一个步骤后点击"下一页"进入下一个步骤。
                </div>
              </div>
            </div>
            
            <div class="text-end">
              <button type="button" class="btn btn-secondary me-2" @click="hideFlowModal">取消</button>
              <button type="button" class="btn btn-primary" @click="saveFlowConfig" :disabled="submittingFlow">
                <span v-if="submittingFlow" class="spinner-border spinner-border-sm me-1"></span>
                {{ isEditingFlow ? '更新流程' : '创建流程' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 流程管理模态框 -->
    <div v-if="showFlowListModal" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">考试流程管理</h5>
            <button type="button" class="btn-close" @click="hideFlowListModal"></button>
          </div>
          <div class="modal-body">
            <div class="d-flex justify-content-between mb-3">
              <div class="btn-group">
                <button class="btn btn-primary" @click="showCreateFlowModal">
                  <i class="bi bi-plus-circle"></i> 创建新流程
                </button>
                <button class="btn btn-success" @click="showExcelImportFlow">
                  <i class="bi bi-file-earmark-excel"></i> 从Excel导入
                </button>
              </div>
              <div class="input-group" style="width: 300px;">
                <span class="input-group-text"><i class="bi bi-search"></i></span>
                <input type="text" class="form-control" placeholder="搜索流程..." v-model="flowSearch">
              </div>
            </div>
            
            <div v-if="loadingFlows" class="text-center">
              <div class="spinner-border spinner-border-sm" role="status"></div>
              <span class="ms-2">加载中...</span>
            </div>
            
            <div v-else>
              <div v-if="examFlows.length === 0" class="text-center text-muted py-4">
                <p>暂无考试流程配置</p>
                <button class="btn btn-primary" @click="showCreateFlowModal">创建第一个流程</button>
              </div>
              
              <div v-else class="table-responsive">
                <table class="table table-hover">
                  <thead>
                    <tr>
                      <th>流程名称</th>
                      <th>考试类别</th>
                      <th>题库类型</th>
                      <th>步骤数</th>
                      <th>状态</th>
                      <th>操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="flow in filteredFlows" :key="flow.id">
                      <td>
                        <strong>{{ flow.name }}</strong>
                        <div v-if="flow.description" class="text-muted small">{{ flow.description }}</div>
                      </td>
                      <td>{{ getExamCategoryName(flow.exam_category_id) }}</td>
                      <td>
                        <span class="badge" :class="flow.question_bank === 'test' ? 'bg-warning' : 'bg-danger'">
                          {{ flow.question_bank === 'test' ? '模拟测试' : '培训考核' }}
                        </span>
                      </td>
                      <td>{{ flow.flow_steps?.length || 0 }}</td>
                      <td>
                        <span class="badge" :class="flow.is_active ? 'bg-success' : 'bg-secondary'">
                          {{ flow.is_active ? '启用' : '停用' }}
                        </span>
                      </td>
                      <td>
                        <div class="btn-group btn-group-sm">
                          <button class="btn btn-outline-primary" @click="editFlow(flow)" title="编辑">
                            <i class="bi bi-pencil"></i>
                          </button>
                          <button class="btn btn-outline-info" @click="previewFlow(flow)" title="预览">
                            <i class="bi bi-eye"></i>
                          </button>
                          <button class="btn btn-outline-danger" @click="deleteFlow(flow.id)" title="删除">
                            <i class="bi bi-trash"></i>
                          </button>
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Excel导入流程配置模态框 -->
    <div v-if="showExcelImportModal" class="modal fade show" style="display: block; background-color: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">从Excel导入考试流程</h5>
            <button type="button" class="btn-close" @click="hideExcelImportModal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-4">
              <h6>第一步：选择Excel文件</h6>
              <div class="file-upload-area" @click="triggerExcelFileInput" @drop="handleExcelFileDrop" @dragover.prevent>
                <input 
                  type="file" 
                  ref="excelFileInput" 
                  @change="handleExcelFileSelect" 
                  accept=".xlsx,.xls" 
                  style="display: none;"
                >
                <div class="file-upload-content" v-if="!excelFile">
                  <i class="bi bi-cloud-upload" style="font-size: 2rem;"></i>
                  <p>点击选择文件或拖拽Excel文件到这里</p>
                  <small class="text-muted">支持 .xlsx, .xls 格式</small>
                </div>
                <div class="file-selected" v-else>
                  <i class="bi bi-file-earmark-excel text-success" style="font-size: 2rem;"></i>
                  <p>{{ excelFile.name }}</p>
                  <small class="text-muted">文件大小: {{ (excelFile.size / 1024).toFixed(2) }} KB</small>
                  <button class="btn btn-sm btn-outline-danger mt-2" @click.stop="removeExcelFile">移除</button>
                </div>
              </div>
              
              <div v-if="excelFile && !parsedSheets.length" class="text-center mt-3">
                <button class="btn btn-primary" @click="parseExcelFile" :disabled="parsingExcel">
                  <span v-if="parsingExcel" class="spinner-border spinner-border-sm me-1"></span>
                  {{ parsingExcel ? '解析中...' : '解析Excel文件' }}
                </button>
              </div>
            </div>

            <div v-if="parsedSheets.length > 0" class="mb-4">
              <h6>第二步：配置流程信息</h6>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">流程名称 *</label>
                  <input type="text" class="form-control" v-model="importFlowData.flow_name" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label">题库类型 *</label>
                  <select class="form-select" v-model="importFlowData.question_bank" required>
                    <option value="">请选择题库类型</option>
                    <option value="test">模拟测试</option>
                    <option value="training">培训考核</option>
                  </select>
                </div>
                <div class="col-md-12">
                  <label class="form-label">考试类别 *</label>
                  <select class="form-select" v-model="importFlowData.exam_category_id" required>
                    <option value="">请选择考试类别</option>
                    <option v-for="category in examCategories" :key="category.id" :value="category.id">
                      {{ category.name }}
                    </option>
                  </select>
                </div>
                <div class="col-md-12">
                  <label class="form-label">流程描述</label>
                  <textarea class="form-control" v-model="importFlowData.description" rows="2" placeholder="请输入流程描述"></textarea>
                </div>
              </div>
            </div>

            <div v-if="parsedSheets.length > 0" class="mb-4">
              <h6>第三步：配置Sheet页类型</h6>
              <div class="table-responsive">
                <table class="table table-sm table-bordered">
                  <thead>
                    <tr>
                      <th>Sheet名称</th>
                      <th style="width: 120px;">步骤类型</th>
                      <th style="width: 100px;">0分题</th>
                      <th style="width: 150px;">范围答案</th>
                      <th style="width: 150px;">试题类别</th>
                      <th>预览</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(config, index) in sheetConfigs" :key="index">
                      <td class="align-middle">
                        <strong>{{ config.sheet_name }}</strong>
                        <div class="small text-muted">索引: {{ config.sheet_index + 1 }}</div>
                      </td>
                      <td>
                        <select class="form-select form-select-sm" v-model="config.step_type">
                          <option value="cover">封面页</option>
                          <option value="info">信息页</option>
                          <option value="question">试题页</option>
                        </select>
                      </td>
                      <td class="text-center align-middle">
                        <div class="form-check">
                          <input class="form-check-input" type="checkbox" v-model="config.is_zero_score" :disabled="config.step_type !== 'question'">
                        </div>
                      </td>
                      <td>
                        <div v-if="config.step_type === 'question'" class="row g-1">
                          <div class="col-12">
                            <div class="form-check">
                              <input class="form-check-input" type="checkbox" v-model="config.accept_range">
                              <label class="form-check-label small">范围答案</label>
                            </div>
                          </div>
                          <div v-if="config.accept_range" class="col-12">
                            <div class="row g-1">
                              <div class="col-6">
                                <input type="number" class="form-control form-control-sm" v-model="config.range_min" placeholder="最小">
                              </div>
                              <div class="col-6">
                                <input type="number" class="form-control form-control-sm" v-model="config.range_max" placeholder="最大">
                              </div>
                            </div>
                          </div>
                        </div>
                        <div v-else class="text-muted small">-</div>
                      </td>
                      <td>
                        <select v-if="config.step_type === 'question'" class="form-select form-select-sm" v-model="config.question_type_id">
                          <option value="">请选择试题类别</option>
                          <option v-for="type in examQuestionTypes" :key="type.id" :value="type.id">
                            {{ type.code }}卷
                          </option>
                        </select>
                        <div v-else class="text-muted small">-</div>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-info" @click="previewSheet(index)" title="预览">
                          <i class="bi bi-eye"></i>
                        </button>
                      </td>
                    </tr>
                  </tbody>
                </table>
                <div class="alert alert-info small">
                  <i class="bi bi-info-circle me-1"></i>
                  系统会根据Sheet内容自动推荐步骤类型，您可以根据需要调整。
                </div>
              </div>
            </div>

            <div class="text-end">
              <button type="button" class="btn btn-secondary me-2" @click="hideExcelImportModal">取消</button>
              <button 
                type="button" 
                class="btn btn-primary" 
                @click="importFlowFromExcel" 
                :disabled="!excelFile || importingFlow || !importFlowData.flow_name || !importFlowData.exam_category_id || !importFlowData.question_bank"
              >
                <span v-if="importingFlow" class="spinner-border spinner-border-sm me-1"></span>
                {{ importingFlow ? '导入中...' : '开始导入' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../services/api'
import * as XLSX from 'xlsx'

export default {
  name: 'QuestionManagement',
  data() {
    return {
      questions: [],
      loading: false,
      submitting: false,
      importing: false,
      parsingExcel: false,
      
      // 筛选条件 - 删除题目形式筛选
      filters: {
        questionBank: '',
        paperType: '',
        examCategoryId: ''
      },
      
      // 当前编辑的题目
      currentQuestion: this.getDefaultQuestion(),
      isEditing: false,
      showModal: false,
      
      // 导入相关
      showImportModalFlag: false,
      selectedFile: null,
      importData: {
        question_bank: '',
        paper_type: '',
        exam_category_id: ''
      },
      
      // 试卷类型
      paperTypes: ['A', 'B', 'C', 'D'],
      
      // 考试类别
      examCategories: [],
      
      // 考试流程相关
      examFlows: [],
      loadingFlows: false,
      showFlowModal: false,
      showFlowListModal: false,
      showExcelImportModal: false,
      isEditingFlow: false,
      submittingFlow: false,
      importingFlow: false,
      flowSearch: '',
      
      currentFlow: {
        name: '',
        description: '',
        exam_category_id: null,
        question_bank: ''
      },
      
      flowSteps: [],
      availableQuestionTypes: [],
      examQuestionTypes: [],
      
      // Excel导入相关
      excelFile: null,
      parsedSheets: [],
      sheetConfigs: [],
      
      importFlowData: {
        flow_name: '',
        description: '',
        exam_category_id: null,
        question_bank: '',
        file_name: ''
      }
    }
  },
  computed: {
    // 统计信息 - 删除选择题和填空题的统计
    totalQuestions() {
      return this.questions.length
    },
    
    testQuestionCount() {
      return this.questions.filter(q => q.question_bank === 'test').length
    },
    
    trainingQuestionCount() {
      return this.questions.filter(q => q.question_bank === 'training').length
    },
    
    uniqueCategories() {
      const categories = this.questions
        .map(q => q.exam_category_id)
        .filter(id => id)
      return new Set(categories).size
    },
    
    // 过滤流程列表
    filteredFlows() {
      if (!this.flowSearch) return this.examFlows
      
      const search = this.flowSearch.toLowerCase()
      return this.examFlows.filter(flow => 
        flow.name.toLowerCase().includes(search) ||
        (flow.description && flow.description.toLowerCase().includes(search)) ||
        this.getExamCategoryName(flow.exam_category_id).toLowerCase().includes(search)
      )
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    getDefaultQuestion() {
      return {
        question_type: 'choice',
        question_text: '',
        options: { A: '', B: '', C: '', D: '' },
        correct_answer: '',
        explanation: '',
        score: 1.0,
        question_bank: '',
        paper_type: '',
        exam_category_id: null
      }
    },
    
    async loadData() {
      await Promise.all([
        this.loadQuestions(),
        this.loadExamCategories(),
        this.loadPaperTypes()
      ])
    },
    
    async loadQuestions() {
      this.loading = true
      try {
        const params = {}
        
        if (this.filters.questionBank) {
          params.question_bank = this.filters.questionBank
        }
        
        if (this.filters.paperType) {
          params.paper_type = this.filters.paperType
        }
        
        if (this.filters.examCategoryId) {
          params.exam_category_id = this.filters.examCategoryId
        }
        
        const response = await api.get('/api/questions', { params })
        this.questions = response.data
      } catch (error) {
        console.error('加载题目时出错:', error)
        alert('加载题目失败')
      } finally {
        this.loading = false
      }
    },
    
    async loadExamCategories() {
      try {
        const response = await api.get('/api/exams/categories')
        this.examCategories = response.data
      } catch (error) {
        console.error('加载考试类别时出错:', error)
      }
    },
    
    loadPaperTypes() {
      const savedPaperTypes = localStorage.getItem('paperTypes')
      if (savedPaperTypes) {
        this.paperTypes = JSON.parse(savedPaperTypes)
      }
    },
    
    // 获取考试类别名称
    getExamCategoryName(categoryId) {
      if (!categoryId) return '未分类'
      const category = this.examCategories.find(c => c.id === categoryId)
      return category ? category.name : '未知'
    },
    
    // 显示添加题目模态框
    showAddModal() {
      this.currentQuestion = this.getDefaultQuestion()
      this.isEditing = false
      this.showModal = true
    },
    
    // 编辑题目
    editQuestion(question) {
      this.currentQuestion = { ...question }
      
      // 处理选项字段
      if (this.currentQuestion.options && typeof this.currentQuestion.options === 'string') {
        try {
          this.currentQuestion.options = JSON.parse(this.currentQuestion.options)
        } catch (e) {
          this.currentQuestion.options = { A: '', B: '', C: '', D: '' }
        }
      } else if (!this.currentQuestion.options) {
        this.currentQuestion.options = { A: '', B: '', C: '', D: '' }
      }
      
      this.isEditing = true
      this.showModal = true
    },
    
    // 隐藏模态框
    hideModal() {
      this.showModal = false
      this.currentQuestion = this.getDefaultQuestion()
      this.submitting = false
    },
    
    // 处理题目类型变化
    handleQuestionTypeChange() {
      if (this.currentQuestion.question_type === 'fill_blank') {
        this.currentQuestion.options = null
        this.currentQuestion.correct_answer = ''
      } else {
        this.currentQuestion.options = { A: '', B: '', C: '', D: '' }
        this.currentQuestion.correct_answer = ''
      }
    },
    
    // 提交题目
    async submitQuestion() {
      this.submitting = true
      try {
        // 验证必填字段
        if (!this.currentQuestion.question_bank) {
          throw new Error('请选择题库类型')
        }
        if (!this.currentQuestion.paper_type) {
          throw new Error('请选择试卷类型')
        }
        if (!this.currentQuestion.question_type) {
          throw new Error('请选择题目形式')
        }
        if (!this.currentQuestion.question_text) {
          throw new Error('请输入题目内容')
        }
        if (!this.currentQuestion.correct_answer) {
          throw new Error('请输入正确答案')
        }
        // 新增：验证考试类别
        if (!this.currentQuestion.exam_category_id) {
          throw new Error('请选择考试类别')
        }
        
        const submitData = {
          question_type: this.currentQuestion.question_type,
          question_text: this.currentQuestion.question_text,
          correct_answer: this.currentQuestion.correct_answer,
          explanation: this.currentQuestion.explanation || '',
          score: 1.0,
          question_bank: this.currentQuestion.question_bank,
          paper_type: this.currentQuestion.paper_type,
          exam_category_id: this.currentQuestion.exam_category_id
        }
        
        // 处理选项
        if (this.currentQuestion.question_type === 'choice' && this.currentQuestion.options) {
          // 过滤空选项
          const filteredOptions = {}
          Object.keys(this.currentQuestion.options).forEach(key => {
            if (this.currentQuestion.options[key] && this.currentQuestion.options[key].trim()) {
              filteredOptions[key] = this.currentQuestion.options[key].trim()
            }
          })
          
          if (Object.keys(filteredOptions).length === 0) {
            throw new Error('选择题必须提供至少一个选项')
          }
          
          submitData.options = filteredOptions
        } else {
          submitData.options = null
        }
        
        let response
        if (this.isEditing) {
          response = await api.put(`/api/questions/${this.currentQuestion.id}`, submitData)
        } else {
          response = await api.post('/api/questions', submitData)
        }
        
        this.hideModal()
        await this.loadQuestions()
        alert('保存成功')
      } catch (error) {
        console.error('保存题目时出错:', error)
        alert(`保存失败: ${error.response?.data?.detail || error.message || '请检查数据格式'}`)
      } finally {
        this.submitting = false
      }
    },
    
    // 删除题目
    async deleteQuestion(questionId) {
      if (!confirm('确定要删除这个题目吗？此操作不可恢复！')) {
        return
      }
      
      try {
        await api.delete(`/api/questions/${questionId}`)
        await this.loadQuestions()
        alert('删除成功')
      } catch (error) {
        console.error('删除题目时出错:', error)
        alert('删除失败，请重试')
      }
    },
    
    // 重置筛选
    resetFilters() {
      this.filters = {
        questionBank: '',
        paperType: '',
        examCategoryId: ''
      }
      this.loadQuestions()
    },
    
    // 导入相关方法
    showImportModal() {
      this.showImportModalFlag = true
    },
    
    hideImportModal() {
      this.showImportModalFlag = false
      this.selectedFile = null
      this.importData = {
        question_bank: '',
        paper_type: '',
        exam_category_id: ''
      }
    },
    
    triggerFileInput() {
      this.$refs.fileInput.click()
    },
    
    handleFileSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.selectedFile = file
      }
    },
    
    handleFileDrop(event) {
      event.preventDefault()
      const file = event.dataTransfer.files[0]
      if (file && (file.name.endsWith('.xlsx') || file.name.endsWith('.xls'))) {
        this.selectedFile = file
      } else {
        alert('请选择Excel文件 (.xlsx 或 .xls)')
      }
    },
    
    removeFile() {
      this.selectedFile = null
      this.$refs.fileInput.value = ''
    },
    
    async downloadTemplate() {
      try {
        const response = await api.get('/api/questions/template', {
          responseType: 'blob'
        })
        
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', '题目导入模板.xlsx')
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('下载模板时出错:', error)
        alert('下载模板失败')
      }
    },
    
    async importQuestions() {
      if (!this.selectedFile) {
        alert('请选择要导入的Excel文件')
        return
      }
      
      if (!this.importData.question_bank || !this.importData.paper_type || !this.importData.exam_category_id) {
        alert('请选择题库类型、试卷类型和考试类别')
        return
      }
      
      this.importing = true
      try {
        const formData = new FormData()
        formData.append('file', this.selectedFile)
        formData.append('question_bank', this.importData.question_bank)
        formData.append('paper_type', this.importData.paper_type)
        formData.append('exam_category_id', this.importData.exam_category_id)
        
        const response = await api.post('/api/questions/import', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        const result = response.data
        let message = `导入完成！成功导入 ${result.imported_count} 道题目`
        
        if (result.errors && result.errors.length > 0) {
          message += `，${result.error_count || result.errors.length} 道题目导入失败`
          // 显示前5个错误
          const errorCount = Math.min(result.errors.length, 5)
          for (let i = 0; i < errorCount; i++) {
            message += `\n${result.errors[i]}`
          }
          if (result.errors.length > 5) {
            message += `\n... 还有 ${result.errors.length - 5} 个错误`
          }
        }
        
        alert(message)
        this.hideImportModal()
        await this.loadQuestions()
      } catch (error) {
        console.error('导入题目时出错:', error)
        alert(`导入失败: ${error.response?.data?.detail || '请检查文件格式'}`)
      } finally {
        this.importing = false
      }
    },
    
    // 导出题库
    async exportQuestions() {
      try {
        // 准备数据
        const data = this.questions.map(question => ({
          '题目ID': question.id,
          '题库类型': question.question_bank === 'test' ? '模拟测试' : '培训考核',
          '试卷类型': question.paper_type ? `${question.paper_type}卷` : '',
          '考试类别': this.getExamCategoryName(question.exam_category_id),
          '题目形式': question.question_type === 'choice' ? '选择题' : '填空题',
          '题目内容': question.question_text,
          '选项A': question.question_type === 'choice' && question.options ? (question.options.A || '') : '',
          '选项B': question.question_type === 'choice' && question.options ? (question.options.B || '') : '',
          '选项C': question.question_type === 'choice' && question.options ? (question.options.C || '') : '',
          '选项D': question.question_type === 'choice' && question.options ? (question.options.D || '') : '',
          '正确答案': question.correct_answer,
          '分值': 1.0,
          '题目解析': question.explanation || '',
          '创建时间': question.created_at ? new Date(question.created_at).toLocaleString('zh-CN') : ''
        }))
        
        // 创建工作簿和工作表
        const wb = XLSX.utils.book_new()
        const ws = XLSX.utils.json_to_sheet(data)
        
        // 设置列宽
        const colWidths = [
          { wch: 8 },   // 题目ID
          { wch: 10 },  // 题库类型
          { wch: 10 },  // 试卷类型
          { wch: 15 },  // 考试类别
          { wch: 8 },   // 题目形式
          { wch: 50 },  // 题目内容
          { wch: 20 },  // 选项A
          { wch: 20 },  // 选项B
          { wch: 20 },  // 选项C
          { wch: 20 },  // 选项D
          { wch: 12 },  // 正确答案
          { wch: 6 },   // 分值
          { wch: 30 },  // 题目解析
          { wch: 20 }   // 创建时间
        ]
        ws['!cols'] = colWidths
        
        // 添加工作表到工作簿
        XLSX.utils.book_append_sheet(wb, ws, '题库数据')
        
        // 生成Excel文件并下载
        const date = new Date().toISOString().split('T')[0]
        XLSX.writeFile(wb, `题库数据_${date}.xlsx`)
      } catch (error) {
        console.error('导出题库时出错:', error)
        alert('导出失败，请重试')
      }
    },
    
    // 考试流程相关方法
    
    // 显示流程列表
    async showFlowManagement() {
      this.showFlowListModal = true
      await this.loadExamFlows()
    },
    
    // 隐藏流程列表
    hideFlowListModal() {
      this.showFlowListModal = false
      this.flowSearch = ''
    },
    
    // 加载考试流程
    async loadExamFlows() {
      this.loadingFlows = true
      try {
        const response = await api.get('/api/exam-flows/configs')
        this.examFlows = response.data
      } catch (error) {
        console.error('加载考试流程失败:', error)
        alert('加载考试流程失败')
      } finally {
        this.loadingFlows = false
      }
    },
    
    // 显示创建流程模态框
    showCreateFlowModal() {
      this.showFlowListModal = false
      this.currentFlow = {
        name: '',
        description: '',
        exam_category_id: null,
        question_bank: ''
      }
      this.flowSteps = []
      this.isEditingFlow = false
      this.showFlowModal = true
    },
    
    // 编辑流程
    async editFlow(flow) {
      try {
        const response = await api.get(`/api/exam-flows/configs/${flow.id}`)
        const flowData = response.data
        
        this.currentFlow = {
          name: flowData.name,
          description: flowData.description || '',
          exam_category_id: flowData.exam_category_id,
          question_bank: flowData.question_bank
        }
        
        // 加载该考试类别的试题类型
        await this.loadQuestionTypesForCategory(flowData.exam_category_id)
        
        // 设置流程步骤
        this.flowSteps = flowData.flow_steps.map(step => ({
          id: step.id,
          step_order: step.step_order,
          step_type: step.step_type,
          step_content: step.step_content || '',
          is_zero_score: step.is_zero_score || false,
          question_type_id: step.question_type_id,
          question_count: step.question_count || 0,
          accept_range: step.accept_range || false,
          range_min: step.range_min,
          range_max: step.range_max
        })).sort((a, b) => a.step_order - b.step_order)
        
        this.isEditingFlow = true
        this.showFlowListModal = false
        this.showFlowModal = true
      } catch (error) {
        console.error('加载流程详情失败:', error)
        alert('加载流程详情失败')
      }
    },
    
    // 加载考试类别的试题类型
    async loadQuestionTypesForCategory(categoryId) {
      try {
        const response = await api.get('/api/exams/question-types', {
          params: { exam_category_id: categoryId, is_active: true }
        })
        this.availableQuestionTypes = response.data
      } catch (error) {
        console.error('加载试题类型失败:', error)
        this.availableQuestionTypes = []
      }
    },
    
    // 隐藏流程模态框
    hideFlowModal() {
      this.showFlowModal = false
      this.currentFlow = {
        name: '',
        description: '',
        exam_category_id: null,
        question_bank: ''
      }
      this.flowSteps = []
      this.availableQuestionTypes = []
    },
    
    // 添加流程步骤
    addFlowStep() {
      const newStep = {
        step_order: this.flowSteps.length + 1,
        step_type: 'cover',
        step_content: '',
        is_zero_score: false,
        question_type_id: null,
        question_count: 1,
        accept_range: false,
        range_min: null,
        range_max: null
      }
      this.flowSteps.push(newStep)
    },
    
    // 移除流程步骤
    removeFlowStep(index) {
      if (!confirm('确定要删除这个步骤吗？')) return
      
      this.flowSteps.splice(index, 1)
      // 重新排序
      this.reorderSteps()
    },
    
    // 重新排序步骤
    reorderSteps() {
      this.flowSteps.forEach((step, index) => {
        step.step_order = index + 1
      })
    },
    
    // 上移步骤
    moveStepUp(index) {
      if (index === 0) return
      
      const temp = this.flowSteps[index]
      this.flowSteps[index] = this.flowSteps[index - 1]
      this.flowSteps[index - 1] = temp
      
      this.reorderSteps()
    },
    
    // 下移步骤
    moveStepDown(index) {
      if (index === this.flowSteps.length - 1) return
      
      const temp = this.flowSteps[index]
      this.flowSteps[index] = this.flowSteps[index + 1]
      this.flowSteps[index + 1] = temp
      
      this.reorderSteps()
    },
    
    // 步骤类型变化处理
    onStepTypeChange(step) {
      // 重置相关字段
      if (step.step_type === 'question') {
        step.question_count = 1
        step.is_zero_score = false
        step.accept_range = false
        step.range_min = null
        step.range_max = null
      } else {
        step.question_type_id = null
        step.question_count = 0
        step.is_zero_score = false
        step.accept_range = false
        step.range_min = null
        step.range_max = null
      }
    },
    
  // 保存流程配置
  async saveFlowConfig() {
    if (!this.currentFlow.name) {
      alert('请输入流程名称')
      return
    }
    
    if (!this.currentFlow.exam_category_id) {
      alert('请选择考试类别')
      return
    }
    
    if (!this.currentFlow.question_bank) {
      alert('请选择题库类型')
      return
    }
    
    // 验证步骤
    if (this.flowSteps.length === 0) {
      alert('请至少添加一个流程步骤')
      return
    }
    
    // 验证每个步骤
    for (const step of this.flowSteps) {
      if (step.step_type === 'question') {
        if (!step.question_type_id) {
          alert(`步骤 ${step.step_order}: 请选择题型类别`)
          return
        }
        if (step.question_count <= 0) {
          alert(`步骤 ${step.step_order}: 请输入有效的题目数量`)
          return
        }
        if (step.accept_range) {
          if (step.range_min === null || step.range_max === null) {
            alert(`步骤 ${step.step_order}: 请输入范围的最小值和最大值`)
            return
          }
          if (step.range_min >= step.range_max) {
            alert(`步骤 ${step.step_order}: 最小值必须小于最大值`)
            return
          }
        }
      }
    }
    
    this.submittingFlow = true
    try {
      const flowData = {
        name: this.currentFlow.name,
        description: this.currentFlow.description,
        exam_category_id: this.currentFlow.exam_category_id,
        question_bank: this.currentFlow.question_bank,
        flow_steps: this.flowSteps.map(step => ({
          step_order: step.step_order,
          step_type: step.step_type,
          step_content: step.step_content || null,
          sheet_name: step.sheet_name || null,
          is_zero_score: step.is_zero_score,
          question_type_id: step.question_type_id,
          question_count: step.question_count,
          accept_range: step.accept_range,
          range_min: step.range_min,
          range_max: step.range_max
        }))
      }
      
      let response
      if (this.isEditingFlow && this.currentFlow.id) {
        // 编辑现有流程
        const flowId = this.currentFlow.id
        
        // 1. 更新流程基本信息
        await api.put(`/api/exam-flows/configs/${flowId}`, {
          name: flowData.name,
          description: flowData.description
        })
        
        // 2. 获取现有步骤并删除（正确的删除方式）
        try {
          const configResponse = await api.get(`/api/exam-flows/configs/${flowId}`)
          const existingSteps = configResponse.data.flow_steps || []
          
          // 删除所有现有步骤
          for (const step of existingSteps) {
            await api.delete(`/api/exam-flows/configs/${flowId}/steps/${step.id}`)
          }
        } catch (error) {
          console.warn('获取或删除现有步骤失败，尝试继续创建新步骤:', error)
        }
        
        // 3. 重新创建所有步骤
        for (const step of flowData.flow_steps) {
          await api.post(`/api/exam-flows/configs/${flowId}/steps`, step)
        }
        
        response = { data: { id: flowId } }
      } else {
        // 创建新流程
        response = await api.post('/api/exam-flows/configs', flowData)
      }
      
      alert(this.isEditingFlow ? '流程更新成功' : '流程创建成功')
      this.hideFlowModal()
      await this.loadExamFlows()
      
    } catch (error) {
      console.error('保存流程失败:', error)
      alert(`保存流程失败: ${error.response?.data?.detail || error.message}`)
    } finally {
      this.submittingFlow = false
    }
  },
    
    // 根据步骤ID查找流程ID
    async findFlowIdByStepId(stepId) {
      try {
        // 简化处理：在编辑时应该已经有完整的流程数据
        // 这里可以根据实际需求实现
        return null
      } catch (error) {
        console.error('查找流程ID失败:', error)
        return null
      }
    },
    
    // 预览流程
    async previewFlow(flow) {
      try {
        const response = await api.get(`/api/exam-flows/configs/${flow.id}/generate-exam`)
        const previewData = response.data
        
        let previewText = `流程预览：${previewData.config.name}\n`
        previewText += `考试类别：${this.getExamCategoryName(previewData.config.exam_category_id)}\n`
        previewText += `题库类型：${previewData.config.question_bank === 'test' ? '模拟测试' : '培训考核'}\n`
        previewText += `总步骤数：${previewData.exam_structure.length}\n`
        previewText += `总题目数：${previewData.total_questions}\n\n`
        
        previewData.exam_structure.forEach(step => {
          previewText += `步骤 ${step.step_order}: ${this.getStepTypeName(step.step_type)}\n`
          
          if (step.step_type === 'cover' || step.step_type === 'info') {
            previewText += `  内容：${step.step_content || '无'}\n`
          } else if (step.step_type === 'question') {
            previewText += `  试题类别：${this.getQuestionTypeName(step.question_type_id)}\n`
            previewText += `  题目数量：${step.question_count}\n`
            previewText += `  0分题：${step.is_zero_score ? '是' : '否'}\n`
            previewText += `  范围答案：${step.accept_range ? `${step.range_min}-${step.range_max}` : '否'}\n`
            if (step.questions && step.questions.length > 0) {
              previewText += `  示例题目：\n`
              step.questions.forEach((q, i) => {
                previewText += `    ${i + 1}. ${q.question_text.substring(0, 50)}...\n`
              })
            }
          }
          previewText += '\n'
        })
        
        alert(previewText)
      } catch (error) {
        console.error('预览流程失败:', error)
        alert('预览流程失败')
      }
    },
    
    // 获取步骤类型名称
    getStepTypeName(type) {
      const types = {
        'cover': '封面页',
        'info': '信息页',
        'question': '试题页'
      }
      return types[type] || type
    },
    
    // 获取试题类型名称
    getQuestionTypeName(typeId) {
      const type = this.availableQuestionTypes.find(t => t.id === typeId)
      return type ? `${type.code}卷` : '未知类型'
    },
    
    // 删除流程
    async deleteFlow(flowId) {
      if (!confirm('确定要删除这个考试流程吗？此操作不可恢复！')) {
        return
      }
      
      try {
        await api.delete(`/api/exam-flows/configs/${flowId}`)
        await this.loadExamFlows()
        alert('删除成功')
      } catch (error) {
        console.error('删除流程失败:', error)
        alert('删除失败，请重试')
      }
    },
    
    // Excel导入流程相关方法
    
    // 显示Excel导入模态框
    async showExcelImportFlow() {
      this.showFlowListModal = false
      this.showExcelImportModal = true
      this.sheetConfigs = []
      this.parsedSheets = []
      this.excelFile = null
      this.importFlowData = {
        flow_name: '',
        description: '',
        exam_category_id: null,
        question_bank: '',
        file_name: ''
      }
    },
    
    // 隐藏Excel导入模态框
    hideExcelImportModal() {
      this.showExcelImportModal = false
      this.excelFile = null
      this.parsedSheets = []
      this.sheetConfigs = []
    },
    
    // 触发Excel文件选择
    triggerExcelFileInput() {
      this.$refs.excelFileInput.click()
    },
    
    // 处理Excel文件选择
    handleExcelFileSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.excelFile = file
        this.importFlowData.file_name = file.name
      }
    },
    
    // 处理Excel文件拖放
    handleExcelFileDrop(event) {
      event.preventDefault()
      const file = event.dataTransfer.files[0]
      if (file && (file.name.endsWith('.xlsx') || file.name.endsWith('.xls'))) {
        this.excelFile = file
        this.importFlowData.file_name = file.name
      } else {
        alert('请选择Excel文件 (.xlsx 或 .xls)')
      }
    },
    
    // 移除Excel文件
    removeExcelFile() {
      this.excelFile = null
      this.importFlowData.file_name = ''
      this.parsedSheets = []
      this.sheetConfigs = []
      if (this.$refs.excelFileInput) {
        this.$refs.excelFileInput.value = ''
      }
    },
    
    // 解析Excel文件
    async parseExcelFile() {
      if (!this.excelFile) {
        alert('请先选择Excel文件')
        return
      }
      
      this.parsingExcel = true
      try {
        const formData = new FormData()
        formData.append('file', this.excelFile)
        
        const response = await api.post('/api/exam-flows/parse-excel', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        
        this.parsedSheets = response.data.sheets
        this.importFlowData.file_name = response.data.file_name
        
        // 初始化sheet配置
        this.sheetConfigs = this.parsedSheets.map(sheet => ({
          sheet_name: sheet.sheet_name,
          sheet_index: sheet.sheet_index,
          step_type: sheet.step_type,
          is_zero_score: false,
          accept_range: false,
          range_min: null,
          range_max: null,
          question_type_id: null
        }))
        
        // 加载所有考试类别的试题类型
        await this.loadAllQuestionTypes()
        
      } catch (error) {
        console.error('解析Excel失败:', error)
        alert(`解析Excel失败: ${error.response?.data?.detail || error.message}`)
      } finally {
        this.parsingExcel = false
      }
    },
    
    // 加载所有试题类型
    async loadAllQuestionTypes() {
      try {
        const response = await api.get('/api/exams/question-types', {
          params: { is_active: true }
        })
        this.examQuestionTypes = response.data
      } catch (error) {
        console.error('加载试题类型失败:', error)
        this.examQuestionTypes = []
      }
    },
    
    // 预览Sheet
    previewSheet(index) {
      const sheet = this.parsedSheets[index]
      if (!sheet || sheet.error) {
        alert('该Sheet解析失败，无法预览')
        return
      }
      
      let previewText = `Sheet名称: ${sheet.sheet_name}\n`
      previewText += `推荐类型: ${this.getStepTypeName(sheet.step_type)}\n`
      previewText += `列数: ${sheet.columns ? sheet.columns.length : 0}\n`
      previewText += `行数: ${sheet.row_count}\n\n`
      
      previewText += `列名: ${sheet.columns ? sheet.columns.join(', ') : '无'}\n\n`
      
      if (sheet.preview && sheet.preview.length > 0) {
        previewText += `数据预览:\n`
        sheet.preview.forEach((row, i) => {
          previewText += `第${i + 1}行: ${JSON.stringify(row)}\n`
        })
      }
      
      alert(previewText)
    },
    
    // 从Excel导入流程
    async importFlowFromExcel() {
      if (!this.excelFile) {
        alert('请先选择Excel文件')
        return
      }
      
      if (!this.importFlowData.flow_name) {
        alert('请输入流程名称')
        return
      }
      
      if (!this.importFlowData.exam_category_id) {
        alert('请选择考试类别')
        return
      }
      
      if (!this.importFlowData.question_bank) {
        alert('请选择题库类型')
        return
      }
      
      // 验证Sheet配置
      let hasQuestionSheet = false
      for (const config of this.sheetConfigs) {
        if (config.step_type === 'question' && !config.question_type_id) {
          alert(`Sheet "${config.sheet_name}" 是试题页，请选择题型类别`)
          return
        }
        if (config.step_type === 'question') {
          hasQuestionSheet = true
        }
      }
      
      if (!hasQuestionSheet) {
        alert('至少需要一个试题页步骤')
        return
      }
      
      this.importingFlow = true
      try {
        const importData = {
          flow_name: this.importFlowData.flow_name,
          description: this.importFlowData.description || '',
          exam_category_id: this.importFlowData.exam_category_id,
          question_bank: this.importFlowData.question_bank,
          file_name: this.importFlowData.file_name,
          sheet_configs: this.sheetConfigs
        }
        
        const response = await api.post('/api/exam-flows/import-from-excel', importData)
        
        alert('考试流程导入成功')
        this.hideExcelImportModal()
        await this.loadExamFlows()
        
      } catch (error) {
        console.error('导入流程失败:', error)
        alert(`导入失败: ${error.response?.data?.detail || error.message}`)
      } finally {
        this.importingFlow = false
      }
    }
  }
}
</script>

<style scoped>
.question-management {
  padding: 20px;
}

.card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  border-radius: 12px;
  margin-bottom: 20px;
}

.stat-item {
  padding: 10px;
}

.stat-item h5 {
  font-weight: bold;
  margin-bottom: 5px;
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

/* 操作列样式 */
.table td:last-child {
  min-width: 180px;
  white-space: nowrap;
}

.badge {
  font-size: 0.75em;
}

.question-text {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 文件上传样式 */
.file-upload-area {
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.file-upload-area:hover {
  border-color: #007bff;
  background-color: #f8f9fa;
}

.file-upload-content {
  color: #6c757d;
}

.file-selected {
  color: #28a745;
}

/* 模态框样式 */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1050;
}

.modal-dialog {
  margin: 1.75rem auto;
}

.modal-content {
  border: none;
  border-radius: 12px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.modal-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom: none;
  border-radius: 12px 12px 0 0;
  padding: 1rem 1.5rem;
}

.btn-close {
  filter: invert(1);
}

/* 添加新的按钮颜色 */
.btn-purple {
  background: linear-gradient(135deg, #6f42c1 0%, #8e24aa 100%);
  color: white;
  border: none;
}

.btn-purple:hover {
  background: linear-gradient(135deg, #5a2d9c 0%, #7b1fa2 100%);
  color: white;
}

/* 流程步骤表格样式 */
.table-sm th {
  background-color: #f8f9fa;
  font-size: 0.875rem;
}

/* 模态框滚动区域 */
.modal-body {
  max-height: 70vh;
  overflow-y: auto;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .question-management {
    padding: 10px;
  }
  
  .table-responsive {
    font-size: 0.9em;
  }
  
  .table th {
    font-size: 0.9em;
    padding: 8px 10px;
  }
  
  .table td {
    padding: 8px 10px;
  }
  
  .modal-dialog {
    margin: 0.5rem;
    max-width: calc(100% - 1rem);
  }
  
  .modal-body {
    padding: 1rem;
  }
  
  .btn-group {
    flex-wrap: wrap;
  }
  
  .btn-group-sm .btn {
    font-size: 0.75rem;
    padding: 0.25rem 0.5rem;
  }
}
</style>