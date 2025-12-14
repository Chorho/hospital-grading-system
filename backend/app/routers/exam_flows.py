from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import json
import pandas as pd
from io import BytesIO
import openpyxl
from openpyxl import Workbook
from fastapi.responses import StreamingResponse
from .. import schemas, database, auth, models

router = APIRouter()

@router.post("/exam-flows/configs", response_model=schemas.ExamFlowConfig)
def create_exam_flow_config(
    config: schemas.ExamFlowConfigCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """创建考试流程配置"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证考试类别是否存在
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == config.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="考试类别不存在")
    
    # 验证题库类型
    if config.question_bank not in ["test", "training"]:
        raise HTTPException(status_code=400, detail="题库类型必须是 'test' 或 'training'")
    
    # 检查是否已存在相同配置
    existing_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.exam_category_id == config.exam_category_id,
        models.ExamFlowConfig.question_bank == config.question_bank,
        models.ExamFlowConfig.is_active == True
    ).first()
    
    if existing_config:
        raise HTTPException(status_code=400, detail="该考试类别和题库类型已存在配置")
    
    # 创建流程配置
    db_config = models.ExamFlowConfig(
        name=config.name,
        description=config.description,
        exam_category_id=config.exam_category_id,
        question_bank=config.question_bank
    )
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    
    # 创建流程步骤
    for step_data in config.flow_steps:
        db_step = models.ExamFlowStep(
            flow_config_id=db_config.id,
            step_order=step_data.step_order,
            step_type=step_data.step_type,
            step_content=step_data.step_content,
            sheet_name=step_data.sheet_name,
            is_zero_score=step_data.is_zero_score,
            question_type_id=step_data.question_type_id,
            question_count=step_data.question_count,
            accept_range=step_data.accept_range,
            range_min=step_data.range_min,
            range_max=step_data.range_max
        )
        db.add(db_step)
    
    db.commit()
    db.refresh(db_config)
    return db_config

@router.get("/exam-flows/configs", response_model=List[schemas.ExamFlowConfig])
def get_exam_flow_configs(
    exam_category_id: Optional[int] = Query(None),
    question_bank: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(True),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取考试流程配置列表"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.is_active == is_active
    )
    
    if exam_category_id:
        query = query.filter(models.ExamFlowConfig.exam_category_id == exam_category_id)
    
    if question_bank:
        query = query.filter(models.ExamFlowConfig.question_bank == question_bank)
    
    configs = query.order_by(models.ExamFlowConfig.created_at.desc()).all()
    return configs

@router.get("/exam-flows/configs/{config_id}", response_model=schemas.ExamFlowConfig)
def get_exam_flow_config(
    config_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取单个考试流程配置"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    return config

@router.put("/exam-flows/configs/{config_id}", response_model=schemas.ExamFlowConfig)
def update_exam_flow_config(
    config_id: int,
    config_update: schemas.ExamFlowConfigUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """更新考试流程配置"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not db_config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    # 更新字段
    for key, value in config_update.dict(exclude_unset=True).items():
        setattr(db_config, key, value)
    
    db.commit()
    db.refresh(db_config)
    return db_config

@router.put("/exam-flows/configs/{config_id}/steps/{step_id}", response_model=schemas.ExamFlowStep)
def update_exam_flow_step(
    config_id: int,
    step_id: int,
    step_update: schemas.ExamFlowStepUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """更新考试流程步骤"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证配置存在
    config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    # 获取步骤
    db_step = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.id == step_id,
        models.ExamFlowStep.flow_config_id == config_id
    ).first()
    
    if not db_step:
        raise HTTPException(status_code=404, detail="流程步骤不存在")
    
    # 验证问题类型
    if step_update.question_type_id:
        question_type = db.query(models.QuestionType).filter(
            models.QuestionType.id == step_update.question_type_id,
            models.QuestionType.is_active == True
        ).first()
        if not question_type:
            raise HTTPException(status_code=400, detail="问题类型不存在")
    
    # 更新字段
    for key, value in step_update.dict(exclude_unset=True).items():
        setattr(db_step, key, value)
    
    db.commit()
    db.refresh(db_step)
    return db_step

@router.post("/exam-flows/configs/{config_id}/steps", response_model=schemas.ExamFlowStep)
def create_exam_flow_step(
    config_id: int,
    step: schemas.ExamFlowStepCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """添加考试流程步骤"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证配置存在
    config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    # 验证问题类型
    if step.question_type_id:
        question_type = db.query(models.QuestionType).filter(
            models.QuestionType.id == step.question_type_id,
            models.QuestionType.is_active == True
        ).first()
        if not question_type:
            raise HTTPException(status_code=400, detail="问题类型不存在")
    
    # 验证步骤类型
    if step.step_type not in ["cover", "question", "info"]:
        raise HTTPException(status_code=400, detail="步骤类型必须是 'cover', 'question' 或 'info'")
    
    # 创建步骤
    db_step = models.ExamFlowStep(
        flow_config_id=config_id,
        step_order=step.step_order,
        step_type=step.step_type,
        step_content=step.step_content,
        sheet_name=step.sheet_name,
        is_zero_score=step.is_zero_score,
        question_type_id=step.question_type_id,
        question_count=step.question_count,
        accept_range=step.accept_range,
        range_min=step.range_min,
        range_max=step.range_max
    )
    db.add(db_step)
    db.commit()
    db.refresh(db_step)
    return db_step

@router.delete("/exam-flows/configs/{config_id}/steps/{step_id}")
def delete_exam_flow_step(
    config_id: int,
    step_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """删除考试流程步骤"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证配置存在
    config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    # 获取并删除步骤
    db_step = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.id == step_id,
        models.ExamFlowStep.flow_config_id == config_id
    ).first()
    
    if not db_step:
        raise HTTPException(status_code=404, detail="流程步骤不存在")
    
    db.delete(db_step)
    db.commit()
    return {"message": "流程步骤删除成功"}

@router.delete("/exam-flows/configs/{config_id}")
def delete_exam_flow_config(
    config_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """删除考试流程配置"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id
    ).first()
    
    if not db_config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    db.delete(db_config)
    db.commit()
    return {"message": "考试流程配置删除成功"}

@router.get("/exam-flows/configs/{config_id}/generate-exam")
def generate_exam_by_flow(
    config_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """根据流程配置生成考试（供测试用）"""
    config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.id == config_id,
        models.ExamFlowConfig.is_active == True
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="考试流程配置不存在")
    
    # 按步骤顺序获取步骤
    steps = db.query(models.ExamFlowStep).filter(
        models.ExamFlowStep.flow_config_id == config_id
    ).order_by(models.ExamFlowStep.step_order).all()
    
    exam_structure = []
    total_questions = 0
    
    for step in steps:
        step_info = {
            "step_order": step.step_order,
            "step_type": step.step_type,
            "step_content": step.step_content,
            "sheet_name": step.sheet_name,
            "is_zero_score": step.is_zero_score,
            "question_type_id": step.question_type_id,
            "question_count": step.question_count,
            "accept_range": step.accept_range,
            "range_min": step.range_min,
            "range_max": step.range_max,
            "questions": []
        }
        
        if step.step_type == "question" and step.question_type_id and step.question_count > 0:
            # 获取对应类型的题目
            questions = db.query(models.Question).filter(
                models.Question.question_type_id == step.question_type_id,
                models.Question.question_bank == config.question_bank,
                models.Question.exam_category_id == config.exam_category_id,
                models.Question.is_active == True
            ).limit(step.question_count).all()
            
            step_info["questions"] = [
                {
                    "id": q.id,
                    "question_text": q.question_text,
                    "question_type": q.question_type,
                    "options": q.options,
                    "score": q.score if not step.is_zero_score else 0.0,
                    "correct_answer": q.correct_answer
                }
                for q in questions
            ]
            
            total_questions += len(questions)
        
        exam_structure.append(step_info)
    
    return {
        "config": {
            "id": config.id,
            "name": config.name,
            "exam_category_id": config.exam_category_id,
            "question_bank": config.question_bank
        },
        "exam_structure": exam_structure,
        "total_questions": total_questions
    }

@router.post("/exam-flows/import-from-excel")
def import_flow_from_excel(
    import_data: schemas.ImportFlowFromExcel,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """从Excel配置导入考试流程"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证考试类别
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == import_data.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=400, detail="考试类别不存在")
    
    # 验证题库类型
    if import_data.question_bank not in ["test", "training"]:
        raise HTTPException(status_code=400, detail="题库类型必须是 'test' 或 'training'")
    
    # 检查是否已存在相同配置
    existing_config = db.query(models.ExamFlowConfig).filter(
        models.ExamFlowConfig.exam_category_id == import_data.exam_category_id,
        models.ExamFlowConfig.question_bank == import_data.question_bank,
        models.ExamFlowConfig.is_active == True
    ).first()
    
    if existing_config:
        raise HTTPException(status_code=400, detail="该考试类别和题库类型已存在配置")
    
    # 创建流程配置 - 移除 source_file 参数
    db_config = models.ExamFlowConfig(
        name=import_data.flow_name,
        description=import_data.description,
        exam_category_id=import_data.exam_category_id,
        question_bank=import_data.question_bank
        # 移除：source_file=import_data.file_name
    )
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    
    # 创建流程步骤
    for index, sheet_config in enumerate(import_data.sheet_configs):
        # 验证问题类型
        question_type_id = None
        if sheet_config.question_type_id:
            q_type = db.query(models.QuestionType).filter(
                models.QuestionType.id == sheet_config.question_type_id,
                models.QuestionType.is_active == True
            ).first()
            if not q_type:
                raise HTTPException(status_code=400, detail=f"Sheet '{sheet_config.sheet_name}' 的问题类型不存在")
            question_type_id = sheet_config.question_type_id
        
        db_step = models.ExamFlowStep(
            flow_config_id=db_config.id,
            step_order=index + 1,
            step_type=sheet_config.step_type,
            sheet_name=sheet_config.sheet_name,
            is_zero_score=sheet_config.is_zero_score,
            question_type_id=question_type_id,
            question_count=0,  # 可以从Excel中读取题目数量
            accept_range=sheet_config.accept_range,
            range_min=sheet_config.range_min,
            range_max=sheet_config.range_max
        )
        db.add(db_step)
    
    db.commit()
    db.refresh(db_config)
    
    return db_config

@router.post("/exam-flows/parse-excel")
def parse_excel_sheets(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """解析Excel文件，获取sheet信息"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件 (.xlsx, .xls)")
    
    try:
        print(f"开始解析Excel文件: {file.filename}")
        
        # 读取Excel文件
        contents = file.file.read()
        print(f"文件大小: {len(contents)} 字节")
        
        excel_file = BytesIO(contents)
        
        try:
            # 获取所有sheet名称
            xls = pd.ExcelFile(excel_file)
            sheet_names = xls.sheet_names
            print(f"找到 {len(sheet_names)} 个sheet: {sheet_names}")
        except Exception as e:
            print(f"打开Excel文件失败: {str(e)}")
            raise HTTPException(status_code=400, detail=f"无法读取Excel文件: {str(e)}")
        
        # 分析每个sheet的内容
        sheets_info = []
        for index, sheet_name in enumerate(sheet_names):
            try:
                print(f"解析sheet {index}: {sheet_name}")
                
                # 重置文件指针
                excel_file.seek(0)
                
                # 尝试读取sheet
                try:
                    df = pd.read_excel(excel_file, sheet_name=sheet_name, nrows=5)  # 只读取前5行进行分析
                    print(f"Sheet '{sheet_name}' 读取成功，形状: {df.shape}")
                except Exception as read_error:
                    print(f"读取sheet '{sheet_name}' 失败: {read_error}")
                    sheets_info.append({
                        "sheet_name": sheet_name,
                        "sheet_index": index,
                        "step_type": "info",
                        "is_zero_score": False,
                        "error": f"读取失败: {str(read_error)}",
                        "columns": [],
                        "row_count": 0
                    })
                    continue
                
                # 判断sheet类型
                step_type = "info"  # 默认信息页
                is_zero_score = False
                
                # 简单的启发式判断
                if df.shape[1] >= 2:  # 至少有2列
                    # 获取列名
                    column_names = []
                    for col in df.columns:
                        try:
                            column_names.append(str(col).lower())
                        except:
                            column_names.append(str(col))
                    
                    column_text = " ".join(column_names)
                    print(f"Sheet '{sheet_name}' 列名: {column_names}")
                    
                    # 判断是否是题目
                    question_keywords = ["题目", "question", "选项", "choice", "答案", "answer"]
                    if any(keyword in column_text for keyword in question_keywords):
                        step_type = "question"
                        print(f"Sheet '{sheet_name}' 判断为: question")
                    
                    # 判断是否是封面
                    cover_keywords = ["封面", "cover", "标题", "title", "首页", "第一页"]
                    if any(keyword in column_text for keyword in cover_keywords):
                        step_type = "cover"
                        print(f"Sheet '{sheet_name}' 判断为: cover")
                
                # 获取预览数据
                preview_data = []
                try:
                    preview_df = df.head(3)  # 取前3行
                    for _, row in preview_df.iterrows():
                        row_dict = {}
                        for col in df.columns:
                            try:
                                value = row[col]
                                # 处理特殊值
                                if pd.isna(value):
                                    value = ""
                                elif isinstance(value, (int, float)):
                                    value = str(value)
                                row_dict[str(col)] = value
                            except:
                                row_dict[str(col)] = ""
                        preview_data.append(row_dict)
                except Exception as preview_error:
                    print(f"生成预览数据失败: {preview_error}")
                    preview_data = []
                
                sheets_info.append({
                    "sheet_name": sheet_name,
                    "sheet_index": index,
                    "step_type": step_type,
                    "is_zero_score": is_zero_score,
                    "columns": [str(col) for col in df.columns],
                    "row_count": len(df),
                    "preview": preview_data
                })
                
            except Exception as sheet_error:
                print(f"处理sheet '{sheet_name}' 时出错: {sheet_error}")
                import traceback
                traceback.print_exc()
                sheets_info.append({
                    "sheet_name": sheet_name,
                    "sheet_index": index,
                    "step_type": "info",
                    "is_zero_score": False,
                    "error": f"处理失败: {str(sheet_error)}",
                    "columns": [],
                    "row_count": 0
                })
        
        return {
            "file_name": file.filename,
            "sheet_count": len(sheet_names),
            "sheets": sheets_info
        }
        
    except Exception as e:
        print(f"解析Excel失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"解析Excel失败: {str(e)}")