from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_deepseek import ChatDeepSeek
import sys
sys.path.append("../models/uie/uie_pytorch_main")
from datasync.utils import MysqlReader,Neo4jWriter
from pprint import pprint
import os
from dotenv import load_dotenv
load_dotenv()
from models.uie.uie_pytorch_main.uie_predictor import UIEPredictor
from bs4 import BeautifulSoup
import html

def html_content_parser(str_html):
    unescaped_html = html.unescape(str_html)
    soup = BeautifulSoup(unescaped_html, 'html.parser')
    return soup.get_text(separator='', strip=True)


class TextSynchronizer:

    def __init__(self):
        self.mysql_reader = MysqlReader()
        self.neo4j_writer = Neo4jWriter()

    def _init_extractor(self):
        llm = ChatDeepSeek(model='deepseek-chat', api_key=os.getenv('DEEPSEEK_API_KEY'))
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

    def test_course(self,course_list):
        schema = ['知识点']

        my_ie = UIEPredictor(model='uie-base', task_path='../models/uie/uie_pytorch_main/checkpoint_course/model_best', schema=schema)

        return my_ie(course_list)
    def sync_course_tag(self):
        # self._init_extractor()
        sql = '''
            select id, course_introduce
            from course_info
        '''
        spu_desc = self.mysql_reader.read(sql)
        ids = [item['id'] for item in spu_desc]
        descs = [item['course_introduce'] for item in spu_desc]
        tags_list = []
        for i in range(0,len(descs),50):
            batch = descs[i:i+50]
            batch_tag_list = self.test_course(batch)
            for tag_list in batch_tag_list:
                if tag_list == {}:
                    tags_list.append(None)
                    continue
                t_list = tag_list['知识点']
                ts = []
                for t in t_list:
                    ts.append(t['text'])
                tags_list.append(ts)
        #tags_list = self.extractor.invoke({'descriptions' : descs})
        print(tags_list)
        tag_properties = []
        relations = []
        for id, tags in zip(ids,  tags_list):
            if tags == None:
                continue
            for index, tag in enumerate(tags):
                tag_id = '_'.join([str(id), str(index)])
                property = {'id': tag_id, 'name': tag}
                tag_properties.append(property)
                relation = {'start_id': id, 'end_id': tag_id}
                relations.append(relation)
        print(tag_properties)
        print(relations)
        self.neo4j_writer.write_nodes('知识点', tag_properties)
        self.neo4j_writer.write_relations('拥有', '课程','知识点',relations)

    def test_chapter(self,chapter_list):
        schema = ['知识点']

        my_ie = UIEPredictor(model='uie-base', task_path='../models/uie/uie_pytorch_main/checkpoint_chapter/model_best',
                             schema=schema)
        return my_ie(chapter_list)
    def sync_chapter_tag(self):
        # self._init_extractor()
        sql = '''
            select id, chapter_name
            from chapter_info
        '''
        spu_desc = self.mysql_reader.read(sql)
        ids = [item['id'] for item in spu_desc]
        descs = [item['chapter_name'] for item in spu_desc]
        tags_list = []
        for i in range(0,len(descs),50):
            batch = descs[i:i+50]
            batch_tag_list = self.test_chapter(batch)
            for tag_list in batch_tag_list:
                if tag_list == {}:
                    tags_list.append(None)
                    continue
                t_list = tag_list['知识点']
                ts = []
                for t in t_list:
                    ts.append(t['text'])
                tags_list.append(ts)
        #tags_list = self.extractor.invoke({'descriptions' : descs})
        print(tags_list)
        tag_properties = []
        relations = []
        for id, tags in zip(ids,  tags_list):
            if tags == None:
                continue
            for index, tag in enumerate(tags):
                tag_id = '_'.join([str(id), str(index)])
                property = {'id': tag_id, 'name': tag}
                tag_properties.append(property)
                relation = {'start_id': id, 'end_id': tag_id}
                relations.append(relation)
        print(tag_properties)
        print(relations)
        self.neo4j_writer.write_nodes('知识点', tag_properties)
        self.neo4j_writer.write_relations('拥有', '章节','知识点',relations)

    def test_question(self,question_list):
        schema = ['知识点']

        my_ie = UIEPredictor(model='uie-base', task_path='../models/uie/uie_pytorch_main/checkpoint_question/model_best',
                             schema=schema)
        return my_ie(question_list)
    def sync_question_tag(self):
        # self._init_extractor()
        sql = '''
            select id, question_txt
            from test_question_info
        '''
        spu_desc = self.mysql_reader.read(sql)
        ids = [item['id'] for item in spu_desc]
        ds =[item['question_txt'] for item in spu_desc]
        descs = []
        for item in ds:
            new = html_content_parser(item)
            if len(new) <= 5:
                descs.append('')
                continue
            descs.append(new)
        tags_list = []
        for i in range(0,len(descs),50):
            batch = descs[i:i+50]
            batch_tag_list = self.test_question(batch)
            for tag_list in batch_tag_list:
                if tag_list == {}:
                    tags_list.append(None)
                    continue
                t_list = tag_list['知识点']
                ts = []
                for t in t_list:
                    ts.append(t['text'])
                tags_list.append(ts)
        #tags_list = self.extractor.invoke({'descriptions' : descs})
        print(tags_list)
        tag_properties = []
        relations = []
        for id, tags in zip(ids,  tags_list):
            if tags == None:
                continue
            for index, tag in enumerate(tags):
                tag_id = '_'.join([str(id), str(index)])
                property = {'id': tag_id, 'name': tag}
                tag_properties.append(property)
                relation = {'start_id': id, 'end_id': tag_id}
                relations.append(relation)
        print(tag_properties)
        print(relations)
        self.neo4j_writer.write_nodes('知识点', tag_properties)
        self.neo4j_writer.write_relations('拥有', '题目','知识点',relations)

    def creat_knowledge_point_with_subject(self):
        cypher = '''
            MATCH (n1:课程)-[r1:拥有]->(n2:知识点),(n1:课程)-[r2:属于]->(n3:学科)
            MERGE (n3)-[new_r:拥有]->(n2)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
    def creat_chapter_with_self(self):
        cypher = '''
            MATCH (course:课程)<-[:属于]-(chapter:章节)-[:拥有]->(kp:知识点)
            WITH course, chapter, kp
            ORDER BY chapter.id
            WITH course, COLLECT(DISTINCT kp) as kps
            UNWIND RANGE(0, SIZE(kps)-1) as i
            UNWIND RANGE(i+1, SIZE(kps)-1) as j
            WITH kps[i] as earlierKp, kps[j] as laterKp  // 先提取出节点变量
            MERGE (laterKp)-[:先修]->(earlierKp)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
    def creat_course_point_with_chapter_point(self):
        cypher = '''
            MATCH (n:课程)-[:拥有]->(m1:知识点)
            MATCH (n)<-[:属于]-(n2:章节)-[:拥有]->(m2:知识点)
            MERGE (m1)-[:包含]->(m2)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
    def creat_course_point_with_question_point(self):
        cypher = '''
            MATCH (n:课程)-[:拥有]->(m1:知识点)
            MATCH (n)-[:拥有]->(n2:题目)-[:拥有]->(m2:知识点)
            WHERE m1 <> m2 
            MERGE (m1)-[:包含]->(m2)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
    def creat_paper_question_point_with_self(self):
        cypher = '''
            MATCH (paper:试卷)-[:拥有]->(question1:题目)-[:拥有]->(kp1:知识点)
            MATCH (paper)-[:拥有]->(question2:题目)-[:拥有]->(kp2:知识点)
            WHERE question1 <> question2 AND kp1 <> kp2  // 避免自环
            
            MERGE (kp1)-[:相关]-(kp2)
            '''
        self.neo4j_writer.driver.execute_query(cypher)
        cypher2 = '''
            MATCH (paper:试卷)-[:拥有]->(question1:题目)-[:拥有]->(kp1:知识点)
            MATCH (paper)-[:拥有]->(question1:题目)-[:拥有]->(kp2:知识点)
            WHERE  kp1 <> kp2  // 避免自环

            MERGE (kp1)-[:相关]-(kp2)'''
        self.neo4j_writer.driver.execute_query(cypher2)
    def creat_chapter_point_with_self(self):
        cypher = '''
            MATCH (n:章节)-[:拥有]->(kp1:知识点)
            MATCH (n)-[:拥有]->(kp2:知识点)
            WHERE  kp1 <> kp2  // 避免自环

            MERGE (kp1)-[:相关]-(kp2)'''
        self.neo4j_writer.driver.execute_query(cypher)
if __name__ == '__main__':
    text_sync = TextSynchronizer()
    # text_sync.sync_course_tag()
    # text_sync.sync_chapter_tag()
    # text_sync.sync_question_tag()
    # text_sync.creat_knowledge_point_with_subject()
    # text_sync.creat_chapter_with_self()
    # text_sync.creat_course_point_with_chapter_point()
    # text_sync.creat_course_point_with_question_point()
    # text_sync.creat_paper_question_point_with_self()
    text_sync.creat_chapter_point_with_self()