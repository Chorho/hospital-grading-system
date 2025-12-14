from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    is_admin: bool = False

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class ExamCategoryBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None

class ExamCategoryCreate(ExamCategoryBase):
    pass

class ExamCategory(ExamCategoryBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class QuestionTypeBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    exam_category_id: int
    is_default: bool = False

class QuestionTypeCreate(QuestionTypeBase):
    pass

class QuestionType(QuestionTypeBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class QuestionBase(BaseModel):
    question_type: str
    question_text: str
    options: Optional[Dict[str, Any]] = None
    correct_answer: str
    explanation: Optional[str] = None
    score: float = 1.0
    category: Optional[str] = None
    question_bank: str
    paper_type: Optional[str] = None
    exam_category_id: Optional[int] = None
    question_type_id: Optional[int] = None

class QuestionCreate(QuestionBase):
    pass

class Question(QuestionBase):
    id: int
    is_active: bool
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ExamSessionBase(BaseModel):
    exam_type: str
    paper_type: Optional[str] = None
    exam_category_id: Optional[int] = None
    question_type_id: Optional[int] = None

class ExamSessionCreate(ExamSessionBase):
    pass

class ExamSession(ExamSessionBase):
    id: int
    user_id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str
    total_score: float
    answers: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    is_pass: Optional[bool] = None
    is_retake: bool = False
    original_session_id: Optional[int] = None
    
    class Config:
        from_attributes = True

class ExamStartRequest(BaseModel):
    exam_type: str
    paper_type: Optional[str] = None
    exam_category_id: Optional[int] = None
    question_type_id: Optional[int] = None

class ExamResult(BaseModel):
    session_id: int
    total_score: float
    is_pass: bool
    pass_score: float = 60.0
    message: str

class RetakeRequest(BaseModel):
    original_session_id: int
    exam_type: str
    exam_category_id: Optional[int] = None

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_admin: Optional[bool] = None
    is_active: Optional[bool] = None

class ImportResult(BaseModel):
    imported_count: int
    total_count: int
    errors: List[str] = []
    error_count: Optional[int] = None

    class Config:
        from_attributes = True

class ChartData(BaseModel):
    labels: List[str]
    data: List[float]

class ScoreDistribution(BaseModel):
    score_ranges: List[str]
    counts: List[int]

class ExamTrend(BaseModel):
    dates: List[str]
    exam_counts: List[int]
    average_scores: List[float]

class UserPerformance(BaseModel):
    username: str
    average_score: float
    exam_count: int
    pass_rate: float

class QuestionDetail(BaseModel):
    question_id: int
    question_text: str
    question_type: str
    options: Optional[Dict[str, Any]] = None
    correct_answer: str
    user_answer: str
    is_correct: bool
    score: float
    obtained_score: float

class ExamDetail(BaseModel):
    session_id: int
    user_id: int
    username: str
    exam_type: str
    paper_type: str
    exam_category_id: Optional[int] = None
    exam_category_name: Optional[str] = None
    total_score: float
    is_pass: bool
    start_time: datetime
    end_time: Optional[datetime] = None
    is_retake: bool = False
    question_details: List[QuestionDetail]

class ExamQuestionsRequest(BaseModel):
    exam_type: str
    paper_type: Optional[str] = None
    exam_category_id: Optional[int] = None
    question_type_id: Optional[int] = None

class QuestionStats(BaseModel):
    question_bank: str
    paper_type: str
    exam_category_id: Optional[int] = None
    exam_category_name: Optional[str] = None
    question_count: int
    choice_count: Optional[int] = 0
    fill_blank_count: Optional[int] = 0

# 新增：查询参数验证模型
class QuestionQueryParams(BaseModel):
    question_bank: Optional[str] = Field(None, description="题库类型: test/training")
    paper_type: Optional[str] = Field(None, description="试卷类型")
    exam_category_id: Optional[int] = Field(None, description="考试类别ID")
    question_type_id: Optional[int] = Field(None, description="考题类型ID")
    question_type: Optional[str] = Field(None, description="题目形式: choice/fill_blank")
    skip: int = Field(0, ge=0, description="跳过数量")
    limit: int = Field(100, ge=1, le=500, description="限制数量")

    class Config:
        from_attributes = True

# 修改 ExamFlowStepBase
class ExamFlowStepBase(BaseModel):
    step_order: int
    step_type: str  # cover, question, info
    step_content: Optional[str] = None
    sheet_name: Optional[str] = None
    is_zero_score: bool = False
    question_type_id: Optional[int] = None
    question_count: int = 0
    accept_range: bool = False
    range_min: Optional[float] = None
    range_max: Optional[float] = None

# 添加考试会话步骤模式
class ExamSessionStepBase(BaseModel):
    step_order: int
    step_type: str
    step_content: Optional[str] = None
    sheet_name: Optional[str] = None
    is_zero_score: bool = False

class ExamSessionStep(ExamSessionStepBase):
    id: int
    session_id: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# 添加Excel导入配置
class ExcelSheetConfig(BaseModel):
    sheet_name: str
    step_type: str  # cover, question, info
    is_zero_score: bool = False
    accept_range: bool = False
    range_min: Optional[float] = None
    range_max: Optional[float] = None
    question_type_id: Optional[int] = None
    sheet_index: Optional[int] = None  # sheet索引号

class ImportFlowFromExcel(BaseModel):
    flow_name: str
    description: Optional[str] = None
    exam_category_id: int
    question_bank: str
    file_name: str
    sheet_configs: List[ExcelSheetConfig]

class ExamFlowStepCreate(ExamFlowStepBase):
    pass

class ExamFlowStep(ExamFlowStepBase):
    id: int
    flow_config_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ExamFlowConfigBase(BaseModel):
    name: str
    description: Optional[str] = None
    exam_category_id: int
    question_bank: str  # test, training

class ExamFlowConfigCreate(ExamFlowConfigBase):
    flow_steps: List[ExamFlowStepCreate] = []

class ExamFlowConfig(ExamFlowConfigBase):
    id: int
    is_active: bool
    created_at: datetime
    flow_steps: List[ExamFlowStep] = []
    
    class Config:
        from_attributes = True

class ExamFlowConfigUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class ExamFlowStepUpdate(BaseModel):
    step_order: Optional[int] = None
    step_type: Optional[str] = None
    step_content: Optional[str] = None
    is_zero_score: Optional[bool] = None
    question_type_id: Optional[int] = None
    question_count: Optional[int] = None