from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_deepseek import ChatDeepSeek

from datasync.utils import MysqlReader,Neo4jWriter



class TextSynchronizer:

    def __init__(self):
        self.mysql_reader = MysqlReader()
        self.neo4j_writer = Neo4jWriter()

    def _init_extractor(self):
        llm = ChatDeepSeek(model='deepseek-chat', api_key='sk-e3c0b9f94e1b4f20ac54390058812dd6')
        prompt = PromptTemplate.from_template('''
            你是一个技术知识提取专家，请从以下课程描述文本中提取技术知识点关键词：
            任务：在描述文本中提取技术知识点关键词。

            要求：
            1. 抽取的知识点关键词必须是文本描述中的原始子字符串，不要生成新的词。
            2. 标签不能重叠。
            3. 每个文本描述最多输出4个标签。
            4. 输出格式必须是 JSON 数组，禁止输出任何额外说明。
            5. 输出顺序必须与输入文本描述列表顺序一一对应。

            示例：
            输入: ["本课程为Java语言入门级教学，涵盖Java语法基础、面向对象编程、集合框架、异常处理等内容。通过大量实例讲解帮助学员快速掌握Java开发的基本技能。"]
            输出: [['Java语言', '面向对象编程', '集合框架', '异常处理']]

            现在请处理：{descriptions}
        ''')
        json_parser = JsonOutputParser()
        self.extractor = prompt | llm | json_parser

    def sync_tag(self):
        self._init_extractor()
        sql = '''
            select id, course_introduce
            from course_info
        '''
        spu_desc = self.mysql_reader.read(sql)
        ids = [item['id'] for item in spu_desc]
        descs = [item['course_introduce'] for item in spu_desc]
        tags_list = self.extractor.invoke({'descriptions' : descs})

        tag_properties = []
        relations = []
        for id, tags in zip(ids,  tags_list):
            for index, tag in enumerate(tags):
                tag_id = '_'.join([str(id), str(index)])
                property = {'id': tag_id, 'name': tag}
                tag_properties.append(property)
                relation = {'start_id': id, 'end_id': tag_id}
                relations.append(relation)
        self.neo4j_writer.write_nodes('知识点', tag_properties)
        self.neo4j_writer.write_relations('拥有', '课程','知识点',relations)
    def creat_knowledge_point_with_subject(self):
        cypher = '''
            MATCH (n1:课程)-[r:拥有]->(n2:知识点)
            MATCH (n1:课程)-[r:属于]->(n3:科目)
            MERGE (n3)-[new_r:拥有]->(n2)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
if __name__ == '__main__':
    text_sync = TextSynchronizer()
    # text_sync.sync_tag()
    text_sync.creat_knowledge_point_with_subject()