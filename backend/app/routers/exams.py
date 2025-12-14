from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime, timedelta
import re
import json
from .. import schemas, database, auth, models

router = APIRouter()

# ========== 考试类别相关API ==========
@router.get("/exams/categories", response_model=List[schemas.ExamCategory])
def get_exam_categories(
    is_active: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    query = db.query(models.ExamCategory)
    
    if is_active is not None:
        query = query.filter(models.ExamCategory.is_active == is_active)
    
    categories = query.order_by(models.ExamCategory.created_at.desc()).all()
    return categories

@router.post("/exams/categories", response_model=schemas.ExamCategory)
def create_exam_category(
    category_data: schemas.ExamCategoryCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing = db.query(models.ExamCategory).filter(
        models.ExamCategory.code == category_data.code
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="考试类别代码已存在")
    
    category = models.ExamCategory(**category_data.dict())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

@router.put("/exams/categories/{category_id}", response_model=schemas.ExamCategory)
def update_exam_category(
    category_id: int,
    category_data: schemas.ExamCategoryBase,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    category = db.query(models.ExamCategory).filter(models.ExamCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="考试类别不存在")
    
    existing = db.query(models.ExamCategory).filter(
        models.ExamCategory.code == category_data.code,
        models.ExamCategory.id != category_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="考试类别代码已存在")
    
    for field, value in category_data.dict().items():
        setattr(category, field, value)
    
    db.commit()
    db.refresh(category)
    return category

@router.delete("/exams/categories/{category_id}")
def delete_exam_category(
    category_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    category = db.query(models.ExamCategory).filter(models.ExamCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="考试类别不存在")
    
    related_questions = db.query(models.Question).filter(
        models.Question.exam_category_id == category_id
    ).first()
    
    if related_questions:
        category.is_active = False
        db.commit()
        return {"message": "考试类别已停用，因为有关联的题目"}
    else:
        db.delete(category)
        db.commit()
        return {"message": "考试类别删除成功"}

# ========== 考题类型相关API ==========
@router.get("/exams/question-types", response_model=List[schemas.QuestionType])
def get_question_types(
    exam_category_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    query = db.query(models.QuestionType)
    
    if exam_category_id is not None:
        query = query.filter(models.QuestionType.exam_category_id == exam_category_id)
    
    if is_active is not None:
        query = query.filter(models.QuestionType.is_active == is_active)
    
    question_types = query.order_by(models.QuestionType.code).all()
    return question_types

@router.post("/exams/question-types", response_model=schemas.QuestionType)
def create_question_type(
    question_type_data: schemas.QuestionTypeCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == question_type_data.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="考试类别不存在")
    
    existing = db.query(models.QuestionType).filter(
        models.QuestionType.code == question_type_data.code,
        models.QuestionType.exam_category_id == question_type_data.exam_category_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="考题类型代码已存在")
    
    question_type = models.QuestionType(**question_type_data.dict())
    db.add(question_type)
    db.commit()
    db.refresh(question_type)
    return question_type

@router.put("/exams/question-types/{type_id}", response_model=schemas.QuestionType)
def update_question_type(
    type_id: int,
    question_type_data: schemas.QuestionTypeBase,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question_type = db.query(models.QuestionType).filter(models.QuestionType.id == type_id).first()
    if not question_type:
        raise HTTPException(status_code=404, detail="考题类型不存在")
    
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == question_type_data.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="考试类别不存在")
    
    existing = db.query(models.QuestionType).filter(
        models.QuestionType.code == question_type_data.code,
        models.QuestionType.exam_category_id == question_type_data.exam_category_id,
        models.QuestionType.id != type_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="考题类型代码已存在")
    
    for field, value in question_type_data.dict().items():
        setattr(question_type, field, value)
    
    db.commit()
    db.refresh(question_type)
    return question_type

@router.delete("/exams/question-types/{type_id}")
def delete_question_type(
    type_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question_type = db.query(models.QuestionType).filter(models.QuestionType.id == type_id).first()
    if not question_type:
        raise HTTPException(status_code=404, detail="考题类型不存在")
    
    related_questions = db.query(models.Question).filter(
        models.Question.question_type_id == type_id
    ).first()
    
    if related_questions:
        question_type.is_active = False
        db.commit()
        return {"message": "考题类型已停用，因为有关联的题目"}
    else:
        db.delete(question_type)
        db.commit()
        return {"message": "考题类型删除成功"}

# ========== 考试结果API（支持筛选和分页） ==========
@router.get("/exams/user-results")
def get_user_exam_results(
    user_id: Optional[int] = Query(None, description="用户ID"),
    exam_type: Optional[str] = Query(None, description="考试类型: test/training"),
    exam_category_id: Optional[int] = Query(None, description="考试类别ID"),
    paper_type: Optional[str] = Query(None, description="试卷类型"),
    start_date: Optional[str] = Query(None, description="开始日期: YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期: YYYY-MM-DD"),
    is_pass: Optional[str] = Query(None, description="是否合格: true/false"),
    is_retake: Optional[str] = Query(None, description="是否补考: true/false"),
    page: Optional[str] = Query("1", description="页码"),
    limit: Optional[str] = Query("20", description="每页数量"),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取用户考试结果（支持筛选和分页）"""
    try:
        # 转换分页参数
        page_int = int(page) if page and page.isdigit() else 1
        limit_int = int(limit) if limit and limit.isdigit() else 20
        
        # 确保参数有效
        if page_int < 1:
            page_int = 1
        if limit_int < 1:
            limit_int = 1
        if limit_int > 100:
            limit_int = 100
        
        query = db.query(models.ExamSession)
        
        # 权限控制：管理员可以查看所有，普通用户只能看自己的
        if current_user.is_admin:
            if user_id:
                query = query.filter(models.ExamSession.user_id == user_id)
        else:
            query = query.filter(models.ExamSession.user_id == current_user.id)
        
        # 筛选条件
        if exam_type:
            query = query.filter(models.ExamSession.exam_type == exam_type)
        
        if exam_category_id:
            query = query.filter(models.ExamSession.exam_category_id == exam_category_id)
        
        if paper_type:
            query = query.filter(models.ExamSession.paper_type == paper_type)
        
        # 时间筛选 - 如果没有提供时间，默认查询最近7天
        from datetime import datetime, timedelta
        
        if not start_date and not end_date:
            # 默认查询最近7天
            end_date_dt = datetime.utcnow()
            start_date_dt = end_date_dt - timedelta(days=7)
            query = query.filter(models.ExamSession.start_time >= start_date_dt)
        else:
            if start_date:
                try:
                    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
                    query = query.filter(models.ExamSession.start_time >= start_dt)
                except ValueError:
                    print(f"开始日期格式错误: {start_date}")
            
            if end_date:
                try:
                    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
                    end_dt = end_dt.replace(hour=23, minute=59, second=59)
                    query = query.filter(models.ExamSession.end_time <= end_dt)
                except ValueError:
                    print(f"结束日期格式错误: {end_date}")
        
        # 只查询已完成的考试
        query = query.filter(models.ExamSession.status == "completed")
        
        # 计算总数
        total_count = query.count()
        
        # 分页
        query = query.order_by(models.ExamSession.end_time.desc())
        query = query.offset((page_int - 1) * limit_int).limit(limit_int)
        
        exam_sessions = query.all()
        
        results = []
        for session in exam_sessions:
            user = db.query(models.User).filter(models.User.id == session.user_id).first()
            
            # 获取考试类别名称
            exam_category_name = None
            if session.exam_category_id:
                category = db.query(models.ExamCategory).filter(
                    models.ExamCategory.id == session.exam_category_id
                ).first()
                if category:
                    exam_category_name = category.name
            
            # 计算是否合格
            is_pass_result = session.total_score >= 60.0 if session.total_score is not None else False
            
            result_data = {
                "session_id": session.id,
                "user_id": session.user_id,
                "username": user.username if user else "未知用户",
                "full_name": user.full_name if user else "",
                "exam_type": session.exam_type,
                "paper_type": session.paper_type,
                "exam_category_id": session.exam_category_id,
                "exam_category_name": exam_category_name,
                "total_score": session.total_score if session.total_score is not None else 0.0,
                "is_pass": is_pass_result,
                "is_retake": session.is_retake if session.is_retake is not None else False,
                "start_time": session.start_time.isoformat() + 'Z' if session.start_time else None,
                "end_time": session.end_time.isoformat() + 'Z' if session.end_time else None,
                "pass_score": 60.0
            }
            results.append(result_data)
        
        return {
            "results": results,
            "total": total_count,
            "page": page_int,
            "limit": limit_int,
            "total_pages": (total_count + limit_int - 1) // limit_int if limit_int > 0 else 1
        }
        
    except Exception as e:
        print(f"查询考试结果时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        # 返回空结果而不是抛出错误
        return {
            "results": [],
            "total": 0,
            "page": 1,
            "limit": 20,
            "total_pages": 1
        }

# ========== 开始考试 ==========
@router.post("/exams/start", response_model=schemas.ExamSession)
def start_exam(
    exam_data: schemas.ExamStartRequest,
    request: Request,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    try:
        print(f"开始考试请求: user_id={current_user.id}, exam_type={exam_data.exam_type}")
        print(f"请求数据: {exam_data.dict()}")
        
        # 强制要求使用考试流程配置
        if not exam_data.exam_category_id:
            raise HTTPException(status_code=400, detail="必须指定考试类别ID")
        
        # 获取考试类别信息
        exam_category = db.query(models.ExamCategory).filter(
            models.ExamCategory.id == exam_data.exam_category_id,
            models.ExamCategory.is_active == True
        ).first()
        
        if not exam_category:
            raise HTTPException(status_code=404, detail="考试类别不存在")
        
        # 获取考试流程配置
        flow_config = db.query(models.ExamFlowConfig).filter(
            models.ExamFlowConfig.exam_category_id == exam_data.exam_category_id,
            models.ExamFlowConfig.question_bank == exam_data.exam_type,
            models.ExamFlowConfig.is_active == True
        ).first()
        
        # 如果没有配置，自动创建默认配置
        if not flow_config:
            print(f"未找到考试流程配置，自动创建默认配置...")
            
            # 获取考试类别下的题目类型
            question_types = db.query(models.QuestionType).filter(
                models.QuestionType.exam_category_id == exam_data.exam_category_id,
                models.QuestionType.is_active == True
            ).all()
            
            if not question_types:
                raise HTTPException(
                    status_code=400, 
                    detail=f"考试类别 '{exam_category.name}' 下没有配置考题类型，无法创建默认流程"
                )
            
            # 创建默认流程配置
            flow_config = models.ExamFlowConfig(
                name=f"{exam_category.name}-{exam_data.exam_type}默认流程",
                description=f"{exam_category.name}的{exam_data.exam_type}默认考试流程",
                exam_category_id=exam_data.exam_category_id,
                question_bank=exam_data.exam_type,
                is_active=True
            )
            db.add(flow_config)
            db.commit()
            db.refresh(flow_config)
            print(f"创建默认流程配置成功: {flow_config.id}")
            
            # 创建默认步骤：一个简单的试题步骤
            step_order = 1
            for q_type in question_types:
                # 统计该类型的题目数量
                question_count = db.query(models.Question).filter(
                    models.Question.exam_category_id == exam_data.exam_category_id,
                    models.Question.question_type_id == q_type.id,
                    models.Question.question_bank == exam_data.exam_type,
                    models.Question.is_active == True
                ).count()
                
                if question_count > 0:
                    default_step = models.ExamFlowStep(
                        flow_config_id=flow_config.id,
                        step_order=step_order,
                        step_type="question",
                        sheet_name=f"{q_type.name}题目",
                        question_type_id=q_type.id,
                        question_count=min(question_count, 10),  # 最多10题
                        is_zero_score=False,
                        accept_range=False
                    )
                    db.add(default_step)
                    step_order += 1
                    print(f"创建试题步骤: {q_type.name}, 题目数量: {min(question_count, 10)}")
            
            # 如果没有创建任何步骤，添加一个提示步骤
            if step_order == 1:
                info_step = models.ExamFlowStep(
                    flow_config_id=flow_config.id,
                    step_order=1,
                    step_type="info",
                    step_content=f"本考试暂无题目，请管理员在题库中添加{exam_category.name}相关的{exam_data.exam_type}题目",
                    sheet_name="提示信息",
                    is_zero_score=False
                )
                db.add(info_step)
                print("创建提示信息步骤")
            
            db.commit()
            db.refresh(flow_config)
            print(f"默认考试流程配置创建完成，共 {step_order-1} 个试题步骤")
        
        print(f"使用考试流程配置: {flow_config.name}")
        
        # === 继续原来的流程化考试逻辑 ===
        
        # 检查是否有未完成的考试
        existing_session = db.query(models.ExamSession).filter(
            models.ExamSession.user_id == current_user.id,
            models.ExamSession.exam_category_id == exam_data.exam_category_id,
            models.ExamSession.exam_type == exam_data.exam_type,
            models.ExamSession.status == "in_progress"
        ).first()
        
        if existing_session:
            print(f"发现未完成的考试会话: {existing_session.id}")
            return existing_session
        
        # 获取流程步骤
        steps = db.query(models.ExamFlowStep).filter(
            models.ExamFlowStep.flow_config_id == flow_config.id
        ).order_by(models.ExamFlowStep.step_order).all()
        
        if not steps:
            raise HTTPException(status_code=400, detail="考试流程配置没有步骤")
        
        # 创建考试会话
        client_host = request.client.host
        session = models.ExamSession(
            user_id=current_user.id,
            exam_type=exam_data.exam_type,
            paper_type=exam_data.paper_type,
            exam_category_id=exam_data.exam_category_id,
            question_type_id=exam_data.question_type_id,
            status="in_progress",
            current_step=1,
            answers={},
            flow_config_id=flow_config.id,
            ip_address=client_host,
            question_details=json.dumps([])
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        # 创建会话步骤记录
        for step in steps:
            session_step = models.ExamSessionStep(
                session_id=session.id,
                step_order=step.step_order,
                step_type=step.step_type,
                step_content=step.step_content,
                sheet_name=step.sheet_name,
                is_zero_score=step.is_zero_score
            )
            db.add(session_step)
        
        db.commit()
        print(f"创建新的流程化考试会话成功: {session.id}")
        return session
        
    except HTTPException:
        raise  # 重新抛出HTTP异常
    except Exception as e:
        print(f"开始考试时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"开始考试失败: {str(e)}")

# ========== 获取考试题目 ==========
@router.get("/exams/questions")
def get_exam_questions(
    exam_type: str,
    paper_type: Optional[str] = None,
    exam_category_id: Optional[int] = None,
    question_type_id: Optional[int] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    query = db.query(models.Question).filter(
        models.Question.question_bank == exam_type,
        models.Question.is_active == True
    )
    
    if paper_type:
        query = query.filter(models.Question.paper_type == paper_type)
    
    if exam_category_id:
        query = query.filter(models.Question.exam_category_id == exam_category_id)
    
    if question_type_id:
        query = query.filter(models.Question.question_type_id == question_type_id)
    
    questions = query.all()
    return questions

# ========== 保存答案 ==========
@router.post("/exams/save-answer")
def save_answer(
    session_id: int,
    question_id: int,
    answer: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    exam_session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not exam_session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if exam_session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    if exam_session.answers is None:
        exam_session.answers = {}
    else:
        exam_session.answers = dict(exam_session.answers)
    
    question_id_str = str(question_id)
    exam_session.answers[question_id_str] = answer
    
    db.commit()
    db.refresh(exam_session)
    
    return {"message": "答案保存成功"}

# ========== 提交考试 ==========
@router.post("/exams/submit", response_model=schemas.ExamSession)
def submit_exam(
    session_id: int = Query(..., description="考试会话ID"),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """提交考试"""
    exam_session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not exam_session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if exam_session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    try:
        total_score = 0.0
        answers = exam_session.answers or {}
        question_details = []  # 新增：保存题目详情
        
        # 获取该考试会话的所有题目
        query = db.query(models.Question).filter(models.Question.is_active == True)
        
        if exam_session.exam_type:
            query = query.filter(models.Question.question_bank == exam_session.exam_type)
        
        if exam_session.paper_type:
            query = query.filter(models.Question.paper_type == exam_session.paper_type)
        
        if exam_session.exam_category_id:
            query = query.filter(models.Question.exam_category_id == exam_session.exam_category_id)
        
        exam_questions = query.all()
        
        # 如果没有找到题目
        if not exam_questions:
            print(f"警告: 未找到匹配的题目，考试类型: {exam_session.exam_type}, 试卷: {exam_session.paper_type}")
            total_score = 0
        else:
            # 计算分数
            for question in exam_questions:
                question_id_str = str(question.id)
                user_answer = answers.get(question_id_str, "")
                
                is_correct = False
                obtained_score = 0.0
                
                if user_answer and question.correct_answer:
                    try:
                        user_clean = str(user_answer).strip().lower()
                        correct_clean = str(question.correct_answer).strip().lower()
                        
                        if question.question_type == 'choice':
                            if user_clean == correct_clean:
                                is_correct = True
                                obtained_score = float(question.score or 1.0)
                                total_score += obtained_score
                        elif question.question_type == 'fill_blank':
                            # 对填空题进行模糊匹配
                            user_clean = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]', '', user_clean)
                            correct_clean = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]', '', correct_clean)
                            if user_clean == correct_clean:
                                is_correct = True
                                obtained_score = float(question.score or 1.0)
                                total_score += obtained_score
                    except Exception as e:
                        print(f"计算第 {question.id} 题分数时出错: {e}")
                        continue
                
                # 保存题目详情
                question_detail = {
                    "question_id": question.id,
                    "question_text": question.question_text,
                    "question_type": question.question_type,
                    "correct_answer": question.correct_answer,
                    "user_answer": user_answer,
                    "is_correct": is_correct,
                    "score": float(question.score or 0),
                    "obtained_score": obtained_score,
                    "explanation": question.explanation or ""
                }
                question_details.append(question_detail)
        
        is_pass = total_score >= 60.0
        
        exam_session.status = "completed"
        exam_session.total_score = float(total_score)
        exam_session.is_pass = is_pass
        exam_session.end_time = datetime.utcnow()
        exam_session.question_details = json.dumps(question_details, ensure_ascii=False)  # 新增：保存题目详情
        
        db.commit()
        db.refresh(exam_session)
        return exam_session
        
    except Exception as e:
        db.rollback()
        print(f"提交考试时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"评分失败: {str(e)}")

# ========== 请求补考 ==========

@router.post("/exams/retake")
def request_retake(
    retake_request: schemas.RetakeRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    original_session = db.query(models.ExamSession).filter(
        models.ExamSession.id == retake_request.original_session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not original_session:
        raise HTTPException(status_code=404, detail="原考试会话不存在")
    
    if original_session.status != "completed":
        raise HTTPException(status_code=400, detail="原考试未完成")
    
    if original_session.is_pass:
        raise HTTPException(status_code=400, detail="考试已合格，无需补考")
    
    existing_retake = db.query(models.ExamSession).filter(
        models.ExamSession.original_session_id == retake_request.original_session_id,
        models.ExamSession.status == "in_progress"
    ).first()
    
    if existing_retake:
        return {"message": "已有进行中的补考", "session_id": existing_retake.id}
    
    retake_session = models.ExamSession(
        user_id=current_user.id,
        exam_type=retake_request.exam_type,
        paper_type=original_session.paper_type,
        exam_category_id=retake_request.exam_category_id or original_session.exam_category_id,
        question_type_id=original_session.question_type_id,  # 正确传递 question_type_id
        ip_address=original_session.ip_address,
        answers={},
        is_retake=True,
        original_session_id=retake_request.original_session_id,
        current_step=1,  # 新增
        question_details=json.dumps([])  # 新增
    )
    
    db.add(retake_session)
    db.commit()
    db.refresh(retake_session)
    
    return {"message": "补考会话创建成功", "session_id": retake_session.id}

# ========== 获取考试结果 ==========
@router.get("/exams/result/{session_id}")
def get_exam_result(
    session_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    exam_session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id
    ).first()
    
    if not exam_session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if not current_user.is_admin and exam_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    user = db.query(models.User).filter(models.User.id == exam_session.user_id).first()
    
    is_pass = exam_session.total_score >= 60.0
    message = "恭喜您考试合格！" if is_pass else f"考试成绩不合格（{exam_session.total_score}分），请参加补考。"
    
    return {
        "session_id": exam_session.id,
        "user_id": exam_session.user_id,
        "username": user.username if user else "未知用户",
        "full_name": user.full_name if user else "",
        "total_score": exam_session.total_score,
        "is_pass": is_pass,
        "pass_score": 60.0,
        "message": message,
        "is_retake": exam_session.is_retake,
        "exam_type": exam_session.exam_type,
        "paper_type": exam_session.paper_type,
        "exam_category_id": exam_session.exam_category_id,
        "end_time": exam_session.end_time.isoformat() + 'Z' if exam_session.end_time else None
    }

# ========== 获取考试详情 ==========
@router.get("/exams/detail/{session_id}")
def get_exam_detail(
    session_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    exam_session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id
    ).first()
    
    if not exam_session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if not current_user.is_admin and exam_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    user = db.query(models.User).filter(models.User.id == exam_session.user_id).first()
    
    question_details = []
    answers = exam_session.answers or {}
    
    # 获取考试题目
    query = db.query(models.Question).filter(models.Question.is_active == True)
    
    if exam_session.exam_type:
        query = query.filter(models.Question.question_bank == exam_session.exam_type)
    
    if exam_session.paper_type:
        query = query.filter(models.Question.paper_type == exam_session.paper_type)
    
    if exam_session.exam_category_id:
        query = query.filter(models.Question.exam_category_id == exam_session.exam_category_id)
    
    questions = query.all()
    
    for question in questions:
        question_id_str = str(question.id)
        user_answer = answers.get(question_id_str, "")
        correct_answer = question.correct_answer or ""
        
        is_correct = False
        obtained_score = 0.0
        
        if user_answer and correct_answer:
            try:
                if question.question_type == 'choice':
                    user_clean = user_answer.strip().lower()
                    correct_clean = correct_answer.strip().lower()
                    if user_clean == correct_clean:
                        is_correct = True
                        obtained_score = float(question.score or 0)
                elif question.question_type == 'fill_blank':
                    user_clean = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]', '', user_answer).lower()
                    correct_clean = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]', '', correct_answer).lower()
                    if user_clean == correct_clean:
                        is_correct = True
                        obtained_score = float(question.score or 0)
            except Exception as e:
                print(f"处理题目 {question.id} 时出错: {e}")
        
        # 处理选项字段
        options = question.options
        if options and isinstance(options, str):
            try:
                options = json.loads(options)
            except:
                options = {}
        
        question_detail = {
            "question_id": question.id,
            "question_text": question.question_text or "",
            "question_type": question.question_type or "",
            "options": options,
            "correct_answer": correct_answer,
            "user_answer": user_answer,
            "is_correct": is_correct,
            "score": float(question.score or 0),
            "obtained_score": obtained_score,
            "explanation": question.explanation or ""
        }
        question_details.append(question_detail)
    
    # 获取考试类别名称
    exam_category_name = None
    if exam_session.exam_category_id:
        category = db.query(models.ExamCategory).filter(
            models.ExamCategory.id == exam_session.exam_category_id
        ).first()
        if category:
            exam_category_name = category.name
    
    # 获取考题类型名称
    question_type_name = None
    if exam_session.question_type_id:
        question_type = db.query(models.QuestionType).filter(
            models.QuestionType.id == exam_session.question_type_id
        ).first()
        if question_type:
            question_type_name = question_type.name
    
    return {
        "session_id": exam_session.id,
        "user_id": exam_session.user_id,
        "username": user.username if user else "未知用户",
        "full_name": user.full_name if user else "",
        "exam_type": exam_session.exam_type or "",
        "paper_type": exam_session.paper_type or "",
        "exam_category_id": exam_session.exam_category_id,
        "exam_category_name": exam_category_name,
        "question_type_id": exam_session.question_type_id,
        "question_type_name": question_type_name,
        "total_score": float(exam_session.total_score or 0),
        "is_pass": bool(exam_session.total_score >= 60.0 if exam_session.total_score is not None else False),
        "start_time": exam_session.start_time.isoformat() + 'Z' if exam_session.start_time else None,
        "end_time": exam_session.end_time.isoformat() + 'Z' if exam_session.end_time else None,
        "is_retake": bool(exam_session.is_retake),
        "question_details": question_details
    }
# ========== 获取所有考试会话 ==========
@router.get("/exams/sessions", response_model=List[schemas.ExamSession])
def get_exam_sessions(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if current_user.is_admin:
        exam_sessions = db.query(models.ExamSession).all()
    else:
        exam_sessions = db.query(models.ExamSession).filter(
            models.ExamSession.user_id == current_user.id
        ).all()
    
    for session in exam_sessions:
        user = db.query(models.User).filter(models.User.id == session.user_id).first()
        if user:
            session.user = user
    
    return exam_sessions

# ========== 获取单个考试会话 ==========
@router.get("/exams/session/{session_id}", response_model=schemas.ExamSession)
def get_exam_session(
    session_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    exam_session = db.query(models.ExamSession).filter(models.ExamSession.id == session_id).first()
    
    if not exam_session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if not current_user.is_admin and exam_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return exam_session

# ========== 获取图表数据（增强版，包含考试类别分析） ==========
@router.get("/exams/chart-data")
def get_chart_data(
    exam_category_id: Optional[int] = None,
    exam_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # 基础查询
    query = db.query(models.ExamSession).filter(
        models.ExamSession.status == "completed"
    )
    
    # 添加筛选条件
    if exam_category_id:
        query = query.filter(models.ExamSession.exam_category_id == exam_category_id)
    
    if exam_type:
        query = query.filter(models.ExamSession.exam_type == exam_type)
    
    # 时间筛选 - 添加错误处理
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(models.ExamSession.start_time >= start_dt)
        except ValueError:
            print(f"日期格式错误: {start_date}")
            pass
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(models.ExamSession.end_time <= end_dt)
        except ValueError:
            print(f"日期格式错误: {end_date}")
            pass
    
    try:
        completed_exams = query.all()
    except Exception as e:
        print(f"查询考试数据时出错: {str(e)}")
        # 返回空数据，避免前端崩溃
        return _get_empty_chart_data()
    
    if not completed_exams:
        return _get_empty_chart_data()
    
    try:
        # 获取考试类别数据
        exam_categories = db.query(models.ExamCategory).filter(
            models.ExamCategory.is_active == True
        ).all()
        
        category_data = {}
        for category in exam_categories:
            category_data[category.id] = {
                "name": category.name,
                "count": 0,
                "total_score": 0,
                "pass_count": 0
            }
        
        # 未分类的考试
        category_data[0] = {
            "name": "未分类",
            "count": 0,
            "total_score": 0,
            "pass_count": 0
        }
        
        # 统计数据
        score_ranges = ["0-59", "60-69", "70-79", "80-89", "90-100"]
        counts = [0, 0, 0, 0, 0]
        
        for exam in completed_exams:
            # 确保 total_score 是数字
            score = exam.total_score if exam.total_score is not None else 0
            
            # 分数分布
            if score < 60:
                counts[0] += 1
            elif score < 70:
                counts[1] += 1
            elif score < 80:
                counts[2] += 1
            elif score < 90:
                counts[3] += 1
            else:
                counts[4] += 1
            
            # 考试类别统计
            category_id = exam.exam_category_id or 0
            if category_id not in category_data:
                # 如果类别不存在，查询一下看看
                category = db.query(models.ExamCategory).filter(
                    models.ExamCategory.id == category_id
                ).first()
                if category:
                    category_data[category_id] = {
                        "name": category.name,
                        "count": 0,
                        "total_score": 0,
                        "pass_count": 0
                    }
                else:
                    # 类别不存在，归为未分类
                    category_id = 0
            
            if category_id in category_data:
                category_data[category_id]["count"] += 1
                category_data[category_id]["total_score"] += score
                if score >= 60:
                    category_data[category_id]["pass_count"] += 1
        
        # 考试趋势数据 - 添加错误处理
        end_date_dt = datetime.utcnow()
        start_date_dt = end_date_dt - timedelta(days=30)
        
        date_counts = {}
        date_scores = {}
        
        for exam in completed_exams:
            if exam.end_time:
                try:
                    if start_date_dt <= exam.end_time <= end_date_dt:
                        date_str = exam.end_time.strftime("%m-%d")
                        if date_str not in date_counts:
                            date_counts[date_str] = 0
                            date_scores[date_str] = []
                        date_counts[date_str] += 1
                        date_scores[date_str].append(exam.total_score if exam.total_score is not None else 0)
                except Exception as e:
                    print(f"处理考试日期时出错: {e}")
                    continue
        
        sorted_dates = sorted(date_counts.keys())
        exam_counts = [date_counts[date] for date in sorted_dates]
        average_scores = []
        for date in sorted_dates:
            if date_scores[date]:
                try:
                    avg = sum(date_scores[date]) / len(date_scores[date])
                    average_scores.append(round(avg, 2))
                except:
                    average_scores.append(0)
            else:
                average_scores.append(0)
        
        # 用户表现数据
        user_stats = {}
        for exam in completed_exams:
            user_id = exam.user_id
            if user_id not in user_stats:
                user = db.query(models.User).filter(models.User.id == user_id).first()
                user_stats[user_id] = {
                    "username": user.username if user else "未知用户",
                    "scores": [],
                    "exam_count": 0,
                    "pass_count": 0
                }
            user_stats[user_id]["scores"].append(exam.total_score if exam.total_score is not None else 0)
            user_stats[user_id]["exam_count"] += 1
            if (exam.total_score or 0) >= 60:
                user_stats[user_id]["pass_count"] += 1
        
        user_performance = []
        for user_id, stats in user_stats.items():
            if stats["exam_count"] > 0 and stats["scores"]:
                try:
                    avg_score = sum(stats["scores"]) / len(stats["scores"])
                    pass_rate = (stats["pass_count"] / stats["exam_count"]) * 100 if stats["exam_count"] > 0 else 0
                    user_performance.append({
                        "username": stats["username"],
                        "average_score": round(avg_score, 2),
                        "exam_count": stats["exam_count"],
                        "pass_rate": round(pass_rate, 2)
                    })
                except:
                    continue
        
        user_performance.sort(key=lambda x: x["average_score"], reverse=True)
        user_performance = user_performance[:10]
        
        # 考试类型分布
        test_count = len([e for e in completed_exams if e.exam_type == "test"])
        training_count = len([e for e in completed_exams if e.exam_type == "training"])
        
        # 考试类别分布
        category_labels = []
        category_counts = []
        category_pass_rates = []
        
        for category_id, data in category_data.items():
            if data["count"] > 0:
                category_labels.append(data["name"])
                category_counts.append(data["count"])
                pass_rate = (data["pass_count"] / data["count"]) * 100 if data["count"] > 0 else 0
                category_pass_rates.append(round(pass_rate, 2))
        
        return {
            "score_distribution": {
                "score_ranges": score_ranges,
                "counts": counts
            },
            "exam_trend": {
                "dates": sorted_dates,
                "exam_counts": exam_counts,
                "average_scores": average_scores
            },
            "user_performance": user_performance,
            "exam_type_distribution": {
                "labels": ["模拟测试", "培训考核"],
                "data": [test_count, training_count]
            },
            "exam_category_distribution": {
                "labels": category_labels,
                "counts": category_counts,
                "pass_rates": category_pass_rates
            }
        }
        
    except Exception as e:
        print(f"处理图表数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        # 返回空数据避免前端崩溃
        return _get_empty_chart_data()

def _get_empty_chart_data():
    """返回空的图表数据"""
    return {
        "score_distribution": {
            "score_ranges": ["0-59", "60-69", "70-79", "80-89", "90-100"],
            "counts": [0, 0, 0, 0, 0]
        },
        "exam_trend": {
            "dates": [],
            "exam_counts": [],
            "average_scores": []
        },
        "user_performance": [],
        "exam_type_distribution": {
            "labels": ["模拟测试", "培训考核"],
            "data": [0, 0]
        },
        "exam_category_distribution": {
            "labels": [],
            "counts": [],
            "pass_rates": []
        }
    }

# ========== 导出考试详情 ==========
@router.get("/exams/export/{session_id}")
def export_exam_detail(
    session_id: int,
    export_format: str = "pdf",
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    exam_detail = get_exam_detail(session_id, db, current_user)
    
    # 这里可以添加导出逻辑，例如生成PDF或Word文档
    # 由于前端已经处理导出，这里主要返回数据
    return exam_detail