import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models import Base, User, Question, ExamCategory, QuestionType
from app.auth import get_password_hash
from app.config import settings

def init_database():
    # 使用配置中的数据库URL
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # 创建所有表（包括新增的）
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # 1. 创建管理员用户
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            admin_user = User(
                username="admin",
                email="admin@hospital.com",
                full_name="系统管理员",
                hashed_password=get_password_hash("admin123"),
                is_admin=True
            )
            db.add(admin_user)
        
        # 2. 创建普通用户
        normal_user = db.query(User).filter(User.username == "user1").first()
        if not normal_user:
            normal_user = User(
                username="user1",
                email="user1@hospital.com",
                full_name="测试用户",
                hashed_password=get_password_hash("user123"),
                is_admin=False
            )
            db.add(normal_user)
        
        # 3. 创建默认的"考核系统"考试类别
        exam_category = db.query(ExamCategory).filter(ExamCategory.code == "assessment_system").first()
        if not exam_category:
            exam_category = ExamCategory(
                name="考核系统",
                code="assessment_system",
                description="医院各系统试题考核"
            )
            db.add(exam_category)
            db.flush()  # 获取ID
        
        # 4. 创建默认的考题类型A
        question_type = db.query(QuestionType).filter(
            QuestionType.code == "A",
            QuestionType.exam_category_id == exam_category.id
        ).first()
        
        if not question_type:
            question_type = QuestionType(
                code="A",
                name="单选题",
                description="单项选择题",
                exam_category_id=exam_category.id,
                is_default=True
            )
            db.add(question_type)
        
        # 5. 创建示例题目（更新为包含考核系统）
        questions_count = db.query(Question).count()
        if questions_count == 0:
            # 测试题库 - A卷
            test_questions = [
                Question(
                    question_type="choice",
                    question_text="医院等级评审的主要目的是什么？",
                    options={
                        "A": "提高医疗质量",
                        "B": "增加医院收入", 
                        "C": "扩大医院规模",
                        "D": "减少医疗纠纷"
                    },
                    correct_answer="A",
                    explanation="医院等级评审的核心目的是提高医疗质量和安全水平。",
                    score=2.0,
                    category="医院管理",
                    question_bank="test",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="choice",
                    question_text="三级甲等医院评审的核心条款有多少项？",
                    options={
                        "A": "10项",
                        "B": "15项",
                        "C": "20项",
                        "D": "25项"
                    },
                    correct_answer="C",
                    explanation="三级甲等医院评审的核心条款为20项。",
                    score=2.0,
                    category="医院管理",
                    question_bank="test",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="fill_blank",
                    question_text="医院感染管理三级组织体系包括医院感染管理委员会、______ 和临床科室医院感染管理小组。",
                    correct_answer="医院感染管理科",
                    explanation="医院感染管理三级组织体系是医院感染管理的重要组织保障。",
                    score=3.0,
                    category="医院感染",
                    question_bank="test",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="choice",
                    question_text="医疗安全不良事件分为几级？",
                    options={
                        "A": "3级",
                        "B": "4级",
                        "C": "5级",
                        "D": "6级"
                    },
                    correct_answer="B",
                    explanation="医疗安全不良事件根据严重程度分为Ⅰ、Ⅱ、Ⅲ、Ⅳ四级。",
                    score=2.0,
                    category="医疗安全",
                    question_bank="test",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="fill_blank",
                    question_text="危重患者抢救成功率应达到______以上。",
                    correct_answer="85%",
                    explanation="危重患者抢救成功率是医院医疗质量的重要指标。",
                    score=3.0,
                    category="医疗质量",
                    question_bank="test",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                )
            ]
            
            # 培训考核题库 - A卷
            training_questions = [
                Question(
                    question_type="choice",
                    question_text="医务人员手卫生的五个时刻不包括以下哪项？",
                    options={
                        "A": "接触患者前",
                        "B": "无菌操作前",
                        "C": "接触患者后",
                        "D": "接触患者周围环境后",
                        "E": "吃饭前"
                    },
                    correct_answer="E",
                    explanation="手卫生五个时刻：接触患者前、无菌操作前、接触患者后、接触患者周围环境后、接触患者体液后。",
                    score=2.0,
                    category="感染控制",
                    question_bank="training",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="choice",
                    question_text="医疗废物分类中，损伤性废物应放入什么颜色的容器？",
                    options={
                        "A": "黄色",
                        "B": "红色",
                        "C": "黑色",
                        "D": "白色"
                    },
                    correct_answer="A",
                    explanation="损伤性废物应放入黄色医疗废物袋或利器盒。",
                    score=2.0,
                    category="医疗废物",
                    question_bank="training",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="fill_blank",
                    question_text="心肺复苏时，成人胸外按压的频率应为每分钟______次。",
                    correct_answer="100-120",
                    explanation="成人CPR胸外按压频率为100-120次/分钟。",
                    score=3.0,
                    category="急救技能",
                    question_bank="training",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="choice",
                    question_text="青霉素皮试液的浓度是多少？",
                    options={
                        "A": "50U/ml",
                        "B": "100U/ml",
                        "C": "200U/ml",
                        "D": "500U/ml"
                    },
                    correct_answer="D",
                    explanation="青霉素皮试液浓度为500U/ml。",
                    score=2.0,
                    category="用药安全",
                    question_bank="training",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                ),
                Question(
                    question_type="fill_blank",
                    question_text="患者跌倒风险评估中，Morse评分≥______分为高风险。",
                    correct_answer="45",
                    explanation="Morse跌倒风险评估量表评分≥45分为高风险。",
                    score=3.0,
                    category="患者安全",
                    question_bank="training",
                    paper_type="A",
                    created_by=1,
                    exam_category_id=exam_category.id,
                    question_type_id=question_type.id
                )
            ]
            
            db.add_all(test_questions)
            db.add_all(training_questions)
        
        db.commit()
        print("✅ 数据库初始化成功！")
        print("管理员账号: admin / admin123")
        print("普通用户账号: user1 / user123")
        print("已创建'考核系统'考试类别和默认考题类型A")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()