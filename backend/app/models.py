from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    exam_sessions = relationship("ExamSession", back_populates="user")

class ExamCategory(Base):
    __tablename__ = "exam_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    code = Column(String(20), unique=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    questions = relationship("Question", back_populates="exam_category")
    question_types = relationship("QuestionType", back_populates="exam_category")

class QuestionType(Base):
    __tablename__ = "question_types"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), nullable=False)
    name = Column(String(50), nullable=False)
    description = Column(Text)
    exam_category_id = Column(Integer, ForeignKey("exam_categories.id"))
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    exam_category = relationship("ExamCategory", back_populates="question_types")
    questions = relationship("Question", back_populates="question_type_rel")

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    question_type = Column(String(20), nullable=False)
    question_text = Column(Text, nullable=False)
    options = Column(JSON)
    correct_answer = Column(String(500), nullable=False)
    explanation = Column(Text)
    score = Column(Float, default=1.0)
    category = Column(String(50))
    question_bank = Column(String(20), nullable=False)
    paper_type = Column(String(10))
    is_active = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 新增字段
    exam_category_id = Column(Integer, ForeignKey("exam_categories.id"), nullable=True)
    question_type_id = Column(Integer, ForeignKey("question_types.id"), nullable=True)
    
    creator = relationship("User")
    exam_category = relationship("ExamCategory", back_populates="questions")
    question_type_rel = relationship("QuestionType", back_populates="questions")

class ExamSession(Base):
    __tablename__ = "exam_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exam_type = Column(String(20), nullable=False)
    paper_type = Column(String(10))
    exam_category_id = Column(Integer, ForeignKey("exam_categories.id"), nullable=True)
    question_type_id = Column(Integer, ForeignKey("question_types.id"), nullable=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    status = Column(String(20), default="in_progress")
    total_score = Column(Float, default=0.0)
    answers = Column(JSON)
    ip_address = Column(String(45))
    is_pass = Column(Boolean)
    is_retake = Column(Boolean, default=False)
    original_session_id = Column(Integer, ForeignKey("exam_sessions.id"))
    
    # 新增字段：考试流程相关
    current_step = Column(Integer, default=1)  # 新增：当前步骤
    flow_config_id = Column(Integer, ForeignKey("exam_flow_configs.id"), nullable=True)  # 新增：流程配置ID
    question_details = Column(Text)  # 新增：存储题目详情JSON
    
    # 关系
    user = relationship("User", back_populates="exam_sessions")
    original_session = relationship("ExamSession", remote_side=[id], backref="retake_sessions")
    exam_category = relationship("ExamCategory")
    question_type = relationship("QuestionType")
    flow_config = relationship("ExamFlowConfig")  # 新增：流程配置关系

class ExamFlowConfig(Base):
    """考试流程配置"""
    __tablename__ = "exam_flow_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    exam_category_id = Column(Integer, ForeignKey("exam_categories.id"), nullable=False)
    question_bank = Column(String(20), nullable=False)  # test: 模拟测试, training: 培训考核
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联关系
    exam_category = relationship("ExamCategory")
    flow_steps = relationship("ExamFlowStep", back_populates="flow_config", cascade="all, delete-orphan")

# 在 ExamFlowStep 模型中添加新字段
class ExamFlowStep(Base):
    """考试流程步骤"""
    __tablename__ = "exam_flow_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    flow_config_id = Column(Integer, ForeignKey("exam_flow_configs.id"), nullable=False)
    step_order = Column(Integer, nullable=False)  # 步骤顺序，从1开始
    step_type = Column(String(20), nullable=False)  # cover: 封面图片, question: 试题, info: 信息页
    step_content = Column(Text)  # 对于cover/info类型，存储说明文字或图片路径
    sheet_name = Column(String(100))  # Excel中的sheet名称
    is_zero_score = Column(Boolean, default=False)  # 是否为0分题
    question_type_id = Column(Integer, ForeignKey("question_types.id"), nullable=True)
    question_count = Column(Integer, default=0)  # 需要抽取的题目数量
    accept_range = Column(Boolean, default=False)  # 是否接受范围答案
    range_min = Column(Float, nullable=True)  # 范围最小值
    range_max = Column(Float, nullable=True)  # 范围最大值
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联关系
    flow_config = relationship("ExamFlowConfig", back_populates="flow_steps")
    question_type = relationship("QuestionType")

# 添加考试会话步骤记录模型
class ExamSessionStep(Base):
    """考试会话步骤记录"""
    __tablename__ = "exam_session_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("exam_sessions.id"), nullable=False)
    step_order = Column(Integer, nullable=False)
    step_type = Column(String(20), nullable=False)
    step_content = Column(Text)
    sheet_name = Column(String(100))
    is_zero_score = Column(Boolean, default=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # 关联关系
    session = relationship("ExamSession", backref="steps")