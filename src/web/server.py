
import os
from dotenv import load_dotenv
load_dotenv()
from langchain_core.output_parsers import JsonOutputParser,StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_deepseek import ChatDeepSeek
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_neo4j import Neo4jVector, Neo4jGraph
from langchain_neo4j.vectorstores.neo4j_vector import SearchType

from configuration import config


class ChatService:
    def __init__(self):
        self.llm = ChatDeepSeek(model='deepseek-chat',api_key=os.getenv('DEEPSEEK_API_KEY'))
        self.embedding_model = HuggingFaceEmbeddings(model_name='BAAI/bge-base-zh-v1.5',
                                                encode_kwargs={'normalize_embedding': True}, )

        self.neo4j_vectors = {
        #     '技术方向':Neo4jVector.from_existing_index(
        #     self.embedding_model,
        #     url=config.NEO4J_CONFIG['uri'],
        #     username=config.NEO4J_CONFIG['auth'][0],
        #     password=config.NEO4J_CONFIG['auth'][1],
        #     index_name = '技术方向_向量索引',
        #     keyword_index_name = '技术方向_全局索引',
        #     search_type=SearchType.HYBRID
        # ),
            '学科':Neo4jVector.from_existing_index(
            self.embedding_model,
            url=config.NEO4J_CONFIG['uri'],
            username=config.NEO4J_CONFIG['auth'][0],
            password=config.NEO4J_CONFIG['auth'][1],
            index_name = '学科_向量索引',
            keyword_index_name = '学科_全局索引',
            search_type=SearchType.HYBRID
        ),
            '课程':Neo4jVector.from_existing_index(
            self.embedding_model,
            url=config.NEO4J_CONFIG['uri'],
            username=config.NEO4J_CONFIG['auth'][0],
            password=config.NEO4J_CONFIG['auth'][1],
            index_name = '课程_向量索引',
            keyword_index_name = '课程_全局索引',
            search_type=SearchType.HYBRID
        ),
            '章节':Neo4jVector.from_existing_index(
            self.embedding_model,
            url=config.NEO4J_CONFIG['uri'],
            username=config.NEO4J_CONFIG['auth'][0],
            password=config.NEO4J_CONFIG['auth'][1],
            index_name = '章节_向量索引',
            keyword_index_name = '章节_全局索引',
            search_type=SearchType.HYBRID
        ),
            '知识点':Neo4jVector.from_existing_index(
            self.embedding_model,
            url=config.NEO4J_CONFIG['uri'],
            username=config.NEO4J_CONFIG['auth'][0],
            password=config.NEO4J_CONFIG['auth'][1],
            index_name = '知识点_向量索引',
            keyword_index_name = '知识点_全局索引',
            search_type=SearchType.HYBRID
        ),
        }
        self.graph = Neo4jGraph(url=config.NEO4J_CONFIG['uri'],
                                username=config.NEO4J_CONFIG['auth'][0],
                                password=config.NEO4J_CONFIG['auth'][1],)
        self.json_parser = JsonOutputParser()
        self.str_parser = StrOutputParser()
    def _generate_cypher(self,question):
        prompt = '''
            你是一个专业的Neo4j Cypher查询生成器。你的任务是根据用户问题生成一条Cypher查询语句，用于从知识图谱中获取回答用户问题所需的信息。

            用户问题：{question}

            知识图谱结构信息：{schema_info}，分清属于和拥有

            要求：
            1. 生成参数化Cypher查询语句，用param_0, param_1等代替具体值
            2. 识别需要对齐的实体
            3. 必须严格使用以下JSON格式输出结果
            {{
              "cypher_query": "生成的Cypher语句",
              "entities_to_align": [
                {{
                  "param_name": "param_0",
                  "entity": "原始实体名称",
                  "label": "节点类型"
                }}
              ]
            }}
            '''
        prompt = PromptTemplate.from_template(prompt)
        # print(prompt)
        prompt = prompt.format(question=question,schema_info=self.graph.schema)

        output = self.llm.invoke(prompt)
        result = self.json_parser.invoke(output)
        return result

    def entity_align(self,entities_to_align):
        for index,entity_to_align in enumerate(entities_to_align):
            label = entity_to_align['label']
            entity = entity_to_align['entity']
            aligned_entity = self.neo4j_vectors[label].similarity_search(entity,k=1)[0].page_content
            entities_to_align[index]['entity'] = aligned_entity
        return entities_to_align
    def chat(self,question):
        result = self._generate_cypher(question)
        cypher = result['cypher_query']
        entities_to_align = result['entities_to_align']
        print(result)
        aligned_entities = self.entity_align(entities_to_align)
        print(aligned_entities)
        query_result = self.execute_query(cypher,aligned_entities)
        # print(query_result)
        answer = self._generate_answer(question,query_result)
        print(answer)
        return answer
    def execute_query(self,cypher,aligned_entities):
        params = {aligned_entity['param_name']:aligned_entity['entity'] for aligned_entity in aligned_entities}
        return self.graph.query(cypher,params=params)
    def _generate_answer(self,question,query_result):
        prompt = '''
                你是一个智能客服，根据用户问题，以及数据库查询结果生成一段简洁、准确的自然语言回答，尽量保留数据库返回的结果。
                用户问题: {question}
                数据库返回结果: {query_result}
            '''
        prompt = prompt.format(question=question,query_result=query_result)
        output = self.llm.invoke(prompt)
        return self.str_parser.invoke(output)

if __name__ == '__main__':
    service = ChatService()
    service.chat('Java相关的课程')