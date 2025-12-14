from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import json
import pandas as pd
from io import BytesIO
import openpyxl
from openpyxl import Workbook
from fastapi.responses import StreamingResponse
from .. import schemas, database, auth, models

router = APIRouter()

@router.post("/questions", response_model=schemas.Question)
def create_question(
    question: schemas.QuestionCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证考试类别是否存在 - 现在为必填项
    if not question.exam_category_id:
        raise HTTPException(status_code=400, detail="考试类别是必填项")
    
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == question.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="考试类别不存在")
    
    # 验证考题类型是否存在
    if question.question_type_id:
        question_type = db.query(models.QuestionType).filter(
            models.QuestionType.id == question.question_type_id,
            models.QuestionType.is_active == True
        ).first()
        if not question_type:
            raise HTTPException(status_code=400, detail="考题类型不存在")
    
    # 处理选项字段，确保是字典格式
    if question.options and isinstance(question.options, str):
        try:
            question.options = json.loads(question.options)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="选项格式错误")
    
    db_question = models.Question(
        **question.dict(),
        created_by=current_user.id
    )
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

@router.get("/questions", response_model=List[schemas.Question])
def read_questions(
    question_bank: Optional[str] = None,
    paper_type: Optional[str] = None,
    exam_category_id: Optional[int] = None,
    question_type_id: Optional[int] = None,
    skip: Optional[str] = "0",  # 改为字符串接收
    limit: Optional[str] = "100",  # 改为字符串接收
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取题目列表（支持多种筛选）"""
    try:
        # 转换参数
        skip_int = int(skip) if skip and skip.isdigit() else 0
        limit_int = int(limit) if limit and limit.isdigit() else 100
        
        # 限制范围
        if skip_int < 0:
            skip_int = 0
        if limit_int > 500:
            limit_int = 500
        if limit_int < 1:
            limit_int = 1
        
        query = db.query(models.Question).filter(models.Question.is_active == True)
        
        if question_bank:
            query = query.filter(models.Question.question_bank == question_bank)
        
        if paper_type:
            query = query.filter(models.Question.paper_type == paper_type)
        
        if exam_category_id:
            query = query.filter(models.Question.exam_category_id == exam_category_id)
        
        if question_type_id:
            query = query.filter(models.Question.question_type_id == question_type_id)
        
        questions = query.offset(skip_int).limit(limit_int).all()
        return questions
        
    except Exception as e:
        print(f"查询题目列表时出错: {str(e)}")
        # 返回空列表而不是错误
        return []

@router.get("/questions/stats")
def get_question_stats(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取题库统计信息"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 获取所有题目
    questions = db.query(models.Question).filter(models.Question.is_active == True).all()
    
    # 按题库类型和试卷类型分组统计
    stats_map = {}
    for question in questions:
        key = f"{question.question_bank}_{question.paper_type}_{question.exam_category_id}"
        
        if key not in stats_map:
            stats_map[key] = {
                "question_bank": question.question_bank,
                "paper_type": question.paper_type,
                "exam_category_id": question.exam_category_id,
                "question_count": 0,
                "choice_count": 0,
                "fill_blank_count": 0
            }
        
        stats_map[key]["question_count"] += 1
        
        if question.question_type == 'choice':
            stats_map[key]["choice_count"] += 1
        elif question.question_type == 'fill_blank':
            stats_map[key]["fill_blank_count"] += 1
    
    # 转换结果并添加考试类别名称
    stats = []
    for key, data in stats_map.items():
        exam_category_name = None
        if data["exam_category_id"]:
            category = db.query(models.ExamCategory).filter(
                models.ExamCategory.id == data["exam_category_id"]
            ).first()
            if category:
                exam_category_name = category.name
        
        stats.append({
            "question_bank": data["question_bank"],
            "paper_type": data["paper_type"],
            "exam_category_id": data["exam_category_id"],
            "exam_category_name": exam_category_name,
            "question_count": data["question_count"],
            "choice_count": data["choice_count"],
            "fill_blank_count": data["fill_blank_count"]
        })
    
    return stats

@router.get("/questions/count")
def get_question_count(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取题目总数统计"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    total = db.query(models.Question).filter(models.Question.is_active == True).count()
    test_count = db.query(models.Question).filter(
        models.Question.is_active == True,
        models.Question.question_bank == 'test'
    ).count()
    training_count = db.query(models.Question).filter(
        models.Question.is_active == True,
        models.Question.question_bank == 'training'
    ).count()
    
    # 获取考试类别数量
    categories_with_questions = db.query(models.Question.exam_category_id).filter(
        models.Question.is_active == True,
        models.Question.exam_category_id.isnot(None)
    ).distinct().count()
    
    return {
        "total": total,
        "test_count": test_count,
        "training_count": training_count,
        "categories_count": categories_with_questions
    }

@router.put("/questions/{question_id}", response_model=schemas.Question)
def update_question(
    question_id: int,
    question: schemas.QuestionCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """更新题目"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not db_question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    # 验证考试类别是否存在 - 现在为必填项
    if not question.exam_category_id:
        raise HTTPException(status_code=400, detail="考试类别是必填项")
    
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == question.exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="考试类别不存在")
    
    # 验证考题类型是否存在
    if question.question_type_id:
        question_type = db.query(models.QuestionType).filter(
            models.QuestionType.id == question.question_type_id,
            models.QuestionType.is_active == True
        ).first()
        if not question_type:
            raise HTTPException(status_code=400, detail="考题类型不存在")
    
    # 处理选项字段
    if question.options and isinstance(question.options, str):
        try:
            question.options = json.loads(question.options)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="选项格式错误")
    
    for key, value in question.dict().items():
        setattr(db_question, key, value)
    
    db.commit()
    db.refresh(db_question)
    return db_question

@router.delete("/questions/{question_id}")
def delete_question(
    question_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """删除题目"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not db_question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    db.delete(db_question)
    db.commit()
    return {"message": "题目删除成功"}

@router.get("/questions/template")
def download_template(
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """下载Excel模板文件"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 创建Excel工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = "题目导入模板"
    
    # 设置表头
    headers = [
        "题目类型", 
        "题目内容", 
        "选项A", "选项B", "选项C", "选项D",
        "正确答案", 
        "题目解析",
        "分类标签"
    ]
    
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)
    
    # 添加说明行
    ws.cell(row=2, column=1, value="说明:")
    ws.cell(row=2, column=2, value="题目类型: choice(选择题) 或 fill_blank(填空题)")
    ws.cell(row=2, column=3, value="选项: 选择题需要填写，填空题留空")
    ws.cell(row=2, column=7, value="正确答案: 选择题填A/B/C/D，填空题填答案")
    
    # 添加示例数据
    examples = [
        # 选择题示例
        [
            "choice", 
            "医院等级评审的主要目的是什么？", 
            "提高医疗质量", "规范医疗行为", "提升服务水平", "以上都是",
            "D", 
            "医院等级评审是全面评估医院综合能力的重要方式",
            "医院等级评审"
        ],
        # 填空题示例
        [
            "fill_blank", 
            "医院感染控制的三要素是___、___、___", 
            "", "", "", "",
            "隔离、消毒、灭菌", 
            "医院感染控制是医疗安全的重要环节",
            "感染控制"
        ]
    ]
    
    for row, example in enumerate(examples, 3):
        for col, value in enumerate(example, 1):
            ws.cell(row=row, column=col, value=value)
    
    # 设置列宽
    column_widths = [12, 40, 20, 20, 20, 20, 12, 30, 15]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width
    
    # 创建响应
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=question_import_template.xlsx"}
    )

@router.post("/questions/import")
def import_questions(
    file: UploadFile = File(...),
    question_bank: str = Form(...),
    paper_type: str = Form(...),
    exam_category_id: int = Form(...),  # 现在为必填
    question_type_id: Optional[int] = Form(None),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """导入Excel题目"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件 (.xlsx, .xls)")
    
    # 验证考试类别是否存在
    category = db.query(models.ExamCategory).filter(
        models.ExamCategory.id == exam_category_id,
        models.ExamCategory.is_active == True
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="考试类别不存在")
    
    try:
        # 读取Excel文件
        contents = file.file.read()
        df = pd.read_excel(BytesIO(contents))
        
        # 验证列名
        required_columns = ["题目类型", "题目内容", "正确答案"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"缺少必要列: {', '.join(missing_columns)}"
            )
        
        imported_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # 验证必填字段
                if pd.isna(row["题目类型"]) or pd.isna(row["题目内容"]) or pd.isna(row["正确答案"]):
                    errors.append(f"第{index+2}行: 必填字段不能为空")
                    continue
                
                question_type = str(row["题目类型"]).strip().lower()
                if question_type not in ["choice", "fill_blank"]:
                    errors.append(f"第{index+2}行: 题目类型必须是 'choice' 或 'fill_blank'")
                    continue
                
                # 构建题目数据
                question_data = {
                    "question_type": question_type,
                    "question_text": str(row["题目内容"]).strip(),
                    "correct_answer": str(row["正确答案"]).strip(),
                    "score": 1.0,  # 默认分值1.0
                    "explanation": str(row["题目解析"]).strip() if pd.notna(row.get("题目解析")) else "",
                    "category": str(row["分类标签"]).strip() if pd.notna(row.get("分类标签")) else "",
                    "question_bank": question_bank,
                    "paper_type": paper_type,
                    "exam_category_id": exam_category_id,
                    "question_type_id": question_type_id
                }
                
                # 处理选项
                if question_type == "choice":
                    options = {}
                    option_keys = ["A", "B", "C", "D"]
                    option_columns = ["选项A", "选项B", "选项C", "选项D"]
                    
                    for key, col in zip(option_keys, option_columns):
                        if col in df.columns and pd.notna(row.get(col)):
                            options[key] = str(row[col]).strip()
                    
                    if not options:
                        errors.append(f"第{index+2}行: 选择题必须提供选项")
                        continue
                    
                    question_data["options"] = options
                else:
                    question_data["options"] = None
                
                # 创建题目
                db_question = models.Question(
                    **question_data,
                    created_by=current_user.id
                )
                db.add(db_question)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"第{index+2}行: {str(e)}")
                continue
        
        db.commit()
        
        result = {
            "imported_count": imported_count,
            "total_count": len(df),
            "errors": errors
        }
        
        if errors:
            result["error_count"] = len(errors)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")

@router.post("/questions/batch-update")
def batch_update_questions(
    question_ids: List[int],
    exam_category_id: Optional[int] = None,
    question_type_id: Optional[int] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """批量更新题目（修改考试类别或考题类型）"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    try:
        updated_count = 0
        
        for question_id in question_ids:
            question = db.query(models.Question).filter(models.Question.id == question_id).first()
            if not question:
                continue
            
            # 更新考试类别
            if exam_category_id is not None:
                if exam_category_id == 0:  # 0表示清空考试类别
                    question.exam_category_id = None
                else:
                    # 验证考试类别是否存在
                    category = db.query(models.ExamCategory).filter(
                        models.ExamCategory.id == exam_category_id,
                        models.ExamCategory.is_active == True
                    ).first()
                    if category:
                        question.exam_category_id = exam_category_id
            
            # 更新考题类型
            if question_type_id is not None:
                if question_type_id == 0:  # 0表示清空考题类型
                    question.question_type_id = None
                else:
                    # 验证考题类型是否存在
                    q_type = db.query(models.QuestionType).filter(
                        models.QuestionType.id == question_type_id,
                        models.QuestionType.is_active == True
                    ).first()
                    if q_type:
                        question.question_type_id = question_type_id
            
            updated_count += 1
        
        db.commit()
        
        return {
            "message": f"成功更新 {updated_count} 道题目",
            "updated_count": updated_count
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量更新失败: {str(e)}")

@router.get("/questions/search")
def search_questions(
    keyword: str = Query(..., description="搜索关键词"),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """搜索题目"""
    query = db.query(models.Question).filter(
        models.Question.is_active == True
    ).filter(
        models.Question.question_text.ilike(f"%{keyword}%") |
        models.Question.explanation.ilike(f"%{keyword}%") |
        models.Question.category.ilike(f"%{keyword}%")
    )
    
    questions = query.limit(50).all()
    
    # 添加考试类别名称
    result = []
    for question in questions:
        question_dict = {
            "id": question.id,
            "question_type": question.question_type,
            "question_text": question.question_text,
            "question_bank": question.question_bank,
            "paper_type": question.paper_type,
            "exam_category_id": question.exam_category_id,
            "question_type_id": question.question_type_id,
            "exam_category_name": None,
            "question_type_name": None
        }
        
        # 获取考试类别名称
        if question.exam_category_id:
            category = db.query(models.ExamCategory).filter(
                models.ExamCategory.id == question.exam_category_id
            ).first()
            if category:
                question_dict["exam_category_name"] = category.name
        
        # 获取考题类型名称
        if question.question_type_id:
            q_type = db.query(models.QuestionType).filter(
                models.QuestionType.id == question.question_type_id
            ).first()
            if q_type:
                question_dict["question_type_name"] = q_type.name
        
        result.append(question_dict)
    
    return result