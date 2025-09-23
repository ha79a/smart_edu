from pprint import pprint
import sys
sys.path.append("./uie_pytorch_main")
from models.uie.uie_pytorch_main.uie_predictor import UIEPredictor
def test_course():
    schema = ['知识点']

    my_ie = UIEPredictor(model='uie-base', task_path='uie_pytorch_main/checkpoint_course/model_best', schema=schema)

    pprint(my_ie("本阶段课程以“实战驱动+分层进阶”为核心特色，从掌握大模型基础操作（指令优化、DeepSeek部署）到高阶应用（AI Agent搭建、Dify本地部署），通过 场景化案例贯穿办公提效、知识库构建、自动化工作流设计等关键领域，结合Coze、Dify等平台实现 全链路实战教学，培养学员在降低技术门槛的同时，具备复杂业务场景的AI整合创新能力。"))

def test_chapter():
    schema = ['知识点']

    my_ie = UIEPredictor(model='uie-base', task_path='uie_pytorch_main/checkpoint_chapter/model_best', schema=schema)

    pprint(my_ie( "day02_11switch-case与if-else的转换及练习"))
def test_question():
    schema = ['知识点']

    my_ie = UIEPredictor(model='uie-base', task_path='uie_pytorch_main/checkpoint_question/model_best', schema=schema)

    pprint(my_ie( "day02_11switch-case与if-else的转换及练习"))


if __name__ == '__main__':
    # test_course()
    # test_chapter()
    test_question()