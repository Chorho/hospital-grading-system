from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional, Dict, Any
import json
from datetime import datetime
from .. import schemas, database, auth, models

router = APIRouter()

@router.post("/flow-exams/start")
def start_flow_exam(
    start_data: schemas.ExamStartRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """开始流程化考试"""
    # 获取考试流程配置
    flow_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.exam_category_id == start_data.exam_category_id,
        models.ExamFlowConfig.question_bank == start_data.exam_type,
        models.ExamFlowConfig.is_active == True
    ).first()
    
    if not flow_config:
        raise HTTPException(status_code=404, detail="未找到对应的考试流程配置")
    
    # 检查是否有未完成的考试
    existing_session = db.query(models.ExamSession).filter(
        models.ExamSession.user_id == current_user.id,
        models.ExamSession.exam_category_id == start_data.exam_category_id,
        models.ExamSession.exam_type == start_data.exam_type,
        models.ExamSession.status == "in_progress"
    ).first()
    
    if existing_session:
        # 返回未完成的考试
        return {
            "session_id": existing_session.id,
            "flow_config_id": flow_config.id,
            "is_resume": True,
            "current_step": existing_session.current_step or 1
        }
    
    # 获取流程步骤
    steps = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == flow_config.id
    ).order_by(models.ExamFlowStep.step_order).all()
    
    if not steps:
        raise HTTPException(status_code=400, detail="考试流程配置没有步骤")
    
    # 创建考试会话
    session = models.ExamSession(
        user_id=current_user.id,
        exam_type=start_data.exam_type,
        paper_type=start_data.paper_type,
        exam_category_id=start_data.exam_category_id,
        question_type_id=start_data.question_type_id,
        status="in_progress",
        current_step=1,
        answers={},
        flow_config_id=flow_config.id,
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
    
    # 如果是试题步骤，预加载题目
    first_step = steps[0]
    questions_data = {}
    
    if first_step.step_type == "question" and first_step.question_type_id:
        # 获取对应类型的题目
        query = db.query(models.Question).filter(
            models.Question.question_type_id == first_step.question_type_id,
            models.Question.question_bank == start_data.exam_type,
            models.Question.exam_category_id == start_data.exam_category_id,
            models.Question.is_active == True
        )
        
        if first_step.is_zero_score:
            query = query.filter(models.Question.score == 0)
        else:
            query = query.filter(models.Question.score > 0)
        
        questions = query.limit(first_step.question_count).all()
        
        questions_data = {
            "questions": [
                {
                    "id": q.id,
                    "question_type": q.question_type,
                    "question_text": q.question_text,
                    "options": q.options,
                    "score": q.score if not first_step.is_zero_score else 0.0,
                    "accept_range": first_step.accept_range,
                    "range_min": first_step.range_min,
                    "range_max": first_step.range_max
                }
                for q in questions
            ]
        }
    
    return {
        "session_id": session.id,
        "flow_config_id": flow_config.id,
        "current_step": 1,
        "total_steps": len(steps),
        "step_type": first_step.step_type,
        "step_content": first_step.step_content,
        "sheet_name": first_step.sheet_name,
        "is_zero_score": first_step.is_zero_score,
        "questions_data": questions_data if first_step.step_type == "question" else None,
        "is_resume": False
    }

@router.get("/flow-exams/step/{session_id}")
def get_current_step(
    session_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取当前步骤信息"""
    session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    # 获取当前步骤的详细信息
    flow_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == session.flow_config_id
    ).first()
    
    if not flow_config:
        raise HTTPException(status_code=404, detail="流程配置不存在")
    
    # 获取当前步骤
    current_step_record = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == session.flow_config_id,
        models.ExamFlowStep.step_order == session.current_step
    ).first()
    
    if not current_step_record:
        raise HTTPException(status_code=404, detail="步骤不存在")
    
    # 如果是试题步骤，获取题目
    questions_data = {}
    if current_step_record.step_type == "question" and current_step_record.question_type_id:
        # 获取对应类型的题目
        query = db.query(models.Question).filter(
            models.Question.question_type_id == current_step_record.question_type_id,
            models.Question.question_bank == session.exam_type,
            models.Question.exam_category_id == session.exam_category_id,
            models.Question.is_active == True
        )
        
        if current_step_record.is_zero_score:
            query = query.filter(models.Question.score == 0)
        else:
            query = query.filter(models.Question.score > 0)
        
        questions = query.limit(current_step_record.question_count).all()
        
        questions_data = {
            "questions": [
                {
                    "id": q.id,
                    "question_type": q.question_type,
                    "question_text": q.question_text,
                    "options": q.options,
                    "score": q.score if not current_step_record.is_zero_score else 0.0,
                    "accept_range": current_step_record.accept_range,
                    "range_min": current_step_record.range_min,
                    "range_max": current_step_record.range_max
                }
                for q in questions
            ]
        }
    
    # 获取总步骤数
    total_steps = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == session.flow_config_id
    ).count()
    
    return {
        "session_id": session.id,
        "current_step": session.current_step,
        "total_steps": total_steps,
        "step_type": current_step_record.step_type,
        "step_content": current_step_record.step_content,
        "sheet_name": current_step_record.sheet_name,
        "is_zero_score": current_step_record.is_zero_score,
        "questions_data": questions_data if current_step_record.step_type == "question" else None
    }

@router.post("/flow-exams/next-step/{session_id}")
def go_to_next_step(
    session_id: int,
    answers: Optional[Dict[str, Any]] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """进入下一步"""
    session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    # 更新当前步骤的答案
    if answers:
        current_answers = session.answers or {}
        step_key = f"step_{session.current_step}"
        current_answers[step_key] = answers
        session.answers = current_answers
        db.commit()
    
    # 标记当前步骤完成
    step_record = db.query(models.ExamSessionStep).filter(
        models.ExamSessionStep.session_id == session_id,
        models.ExamSessionStep.step_order == session.current_step
    ).first()
    
    if step_record:
        step_record.completed_at = datetime.utcnow()
        db.commit()
    
    # 获取总步骤数
    total_steps = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == session.flow_config_id
    ).count()
    
    # 检查是否为最后一步
    if session.current_step >= total_steps:
        # 自动提交考试
        return submit_flow_exam(session_id, db, current_user)
    
    # 进入下一步
    session.current_step += 1
    
    # 获取下一步信息
    next_step = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == session.flow_config_id,
        models.ExamFlowStep.step_order == session.current_step
    ).first()
    
    if not next_step:
        raise HTTPException(status_code=404, detail="下一步不存在")
    
    db.commit()
    
    # 如果是试题步骤，获取题目
    questions_data = {}
    if next_step.step_type == "question" and next_step.question_type_id:
        # 获取对应类型的题目
        query = db.query(models.Question).filter(
            models.Question.question_type_id == next_step.question_type_id,
            models.Question.question_bank == session.exam_type,
            models.Question.exam_category_id == session.exam_category_id,
            models.Question.is_active == True
        )
        
        if next_step.is_zero_score:
            query = query.filter(models.Question.score == 0)
        else:
            query = query.filter(models.Question.score > 0)
        
        questions = query.limit(next_step.question_count).all()
        
        questions_data = {
            "questions": [
                {
                    "id": q.id,
                    "question_type": q.question_type,
                    "question_text": q.question_text,
                    "options": q.options,
                    "score": q.score if not next_step.is_zero_score else 0.0,
                    "accept_range": next_step.accept_range,
                    "range_min": next_step.range_min,
                    "range_max": next_step.range_max
                }
                for q in questions
            ]
        }
    
    return {
        "session_id": session.id,
        "current_step": session.current_step,
        "total_steps": total_steps,
        "step_type": next_step.step_type,
        "step_content": next_step.step_content,
        "sheet_name": next_step.sheet_name,
        "is_zero_score": next_step.is_zero_score,
        "questions_data": questions_data if next_step.step_type == "question" else None
    }

@router.post("/flow-exams/submit/{session_id}")
def submit_flow_exam(
    session_id: int,
    answers: Optional[Dict[str, Any]] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """提交流程化考试"""
    session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    # 更新最后一步的答案
    if answers:
        current_answers = session.answers or {}
        step_key = f"step_{session.current_step}"
        current_answers[step_key] = answers
        session.answers = current_answers
        db.commit()
    
    # 计算总分
    total_score = 0.0
    question_details = []
    
    # 获取所有步骤
    steps = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == session.flow_config_id
    ).order_by(models.ExamFlowStep.step_order).all()
    
    # 获取答案
    all_answers = session.answers or {}
    
    for step in steps:
        if step.step_type != "question":
            continue
        
        step_key = f"step_{step.step_order}"
        step_answers = all_answers.get(step_key, {})
        
        if step.question_type_id:
            # 获取这个步骤的所有题目
            query = db.query(models.Question).filter(
                models.Question.question_type_id == step.question_type_id,
                models.Question.question_bank == session.exam_type,
                models.Question.exam_category_id == session.exam_category_id,
                models.Question.is_active == True
            )
            
            if step.is_zero_score:
                query = query.filter(models.Question.score == 0)
            else:
                query = query.filter(models.Question.score > 0)
            
            questions = query.limit(step.question_count).all()
            
            for question in questions:
                user_answer = step_answers.get(str(question.id), "")
                is_correct = False
                obtained_score = 0.0
                
                if user_answer:
                    # 判断答案是否正确
                    if step.accept_range and step.range_min is not None and step.range_max is not None:
                        # 范围答案判断
                        try:
                            user_value = float(user_answer)
                            is_correct = step.range_min <= user_value <= step.range_max
                        except ValueError:
                            is_correct = False
                    else:
                        # 精确答案判断
                        is_correct = user_answer.strip().lower() == question.correct_answer.strip().lower()
                    
                    obtained_score = question.score if (is_correct and not step.is_zero_score) else 0.0
                    total_score += obtained_score
                
                question_details.append({
                    "question_id": question.id,
                    "question_text": question.question_text,
                    "question_type": question.question_type,
                    "options": question.options,
                    "correct_answer": question.correct_answer,
                    "user_answer": user_answer,
                    "is_correct": is_correct,
                    "score": question.score,
                    "obtained_score": obtained_score,
                    "step_order": step.step_order,
                    "is_zero_score": step.is_zero_score,
                    "accept_range": step.accept_range
                })
    
    # 更新考试会话
    session.status = "completed"
    session.end_time = datetime.utcnow()
    session.total_score = total_score
    session.is_pass = total_score >= 60.0
    
    # 保存题目详情
    session.question_details = json.dumps(question_details, ensure_ascii=False)
    
    db.commit()
    
    return {
        "session_id": session.id,
        "total_score": total_score,
        "is_pass": session.is_pass,
        "pass_score": 60.0,
        "message": "考试提交成功",
        "question_count": len(question_details),
        "completed_at": session.end_time
    }

@router.post("/flow-exams/save-answer/{session_id}")
def save_step_answer(
    session_id: int,
    step_order: int,
    answers: Dict[str, Any],
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """保存步骤答案"""
    session = db.query(models.ExamSession).filter(
        models.ExamSession.id == session_id,
        models.ExamSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考试会话不存在")
    
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="考试已结束")
    
    # 验证步骤顺序
    if step_order != session.current_step:
        raise HTTPException(status_code=400, detail="只能保存当前步骤的答案")
    
    # 更新答案
    current_answers = session.answers or {}
    step_key = f"step_{step_order}"
    current_answers[step_key] = answers
    session.answers = current_answers
    
    db.commit()
    
    return {"message": "答案保存成功"}