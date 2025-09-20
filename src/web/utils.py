from dotenv import load_dotenv
load_dotenv()
from langchain_community.vectorstores import Neo4jVector
from langchain_neo4j.vectorstores.neo4j_vector import SearchType


from langchain_huggingface import HuggingFaceEmbeddings
from langchain_neo4j import Neo4jGraph

from configuration import config


class IndexUtil():

    def __init__(self):
        self.graph = Neo4jGraph(url=config.NEO4J_CONFIG['uri'],
                                username = config.NEO4J_CONFIG['auth'][0],
                                password = config.NEO4J_CONFIG['auth'][1])
        self.embedding_model = HuggingFaceEmbeddings(model_name = 'BAAI/bge-base-zh-v1.5',
                                                     encode_kwargs = {'normalize_embedding': True},)
    def create_full_text_index(self,index_name,label,property):
        cypher = f'''
            CREATE FULLTEXT INDEX {index_name} IF NOT EXISTS 
            FOR (n:{label}) ON EACH [n.{property}];
        '''
        self.graph.query(cypher)

    def create_vector_index(self,index_name,label,source_property,embedding_property):
        embedding_dim = self._add_embedding(label,source_property,embedding_property)
        cypher = f'''
            CREATE VECTOR INDEX {index_name} IF NOT EXISTS 
            FOR (m:{label})
            ON m.{embedding_property}
            OPTIONS {{indexConfig: {{
                `vector.dimensions`: {embedding_dim},
                `vector.similarity_function`: 'cosine'
                        }}
            }}
        '''
        self.graph.query(cypher)

    def _add_embedding(self,label,source_property,embedding_property):
        cypher = f'''
            MATCH (n:{label}) RETURN n.{source_property} AS text,id(n) AS id
        '''
        results = self.graph.query(cypher)
        # print(results)
        docs = [result['text'] for result in results]
        embeddings = self.embedding_model.embed_documents(docs)
        # print(embedding)
        batch = []
        for result,embedding in zip(results, embeddings):
            item = {'id':result['id'],'embedding':embedding}
            batch.append(item)
        cypher = f'''
            UNWIND $batch AS item
            MATCH (n:{label}) WHERE id(n) = item.id
            SET n.{embedding_property} = item.embedding
            '''
        self.graph.query(cypher,params={'batch' : batch})
        return len(embeddings[0])


if __name__ == '__main__':
    index = IndexUtil()
    # index.create_full_text_index('技术方向_全局索引','技术方向','name')
    # index.create_vector_index('技术方向_向量索引','技术方向','name','embedding')

    index.create_full_text_index('学科_全局索引', '学科', 'name')
    index.create_vector_index('学科_向量索引', '学科', 'name', 'embedding')

    index.create_full_text_index('课程_全局索引', '课程', 'name')
    index.create_vector_index('课程_向量索引', '课程', 'name', 'embedding')

    index.create_full_text_index('章节_全局索引', '章节', 'name')
    index.create_vector_index('章节_向量索引', '章节', 'name', 'embedding')

    index.create_full_text_index('知识点_全局索引', '知识点', 'name')
    index.create_vector_index('知识点_向量索引', '知识点', 'name', 'embedding')

    # index_name = 'trademark_full_vector_index'
    # keyword_index_name = 'trademark_full_text_index'
    #
    # embedding_model = HuggingFaceEmbeddings(model_name='BAAI/bge-base-zh-v1.5',
    #                                              encode_kwargs={'normalize_embedding': True}, )
    #
    # store = Neo4jVector.from_existing_index(
    #     embedding_model,
    #     url=config.NEO4J_CONFIG['uri'],
    #     username=config.NEO4J_CONFIG['auth'][0],
    #     password=config.NEO4J_CONFIG['auth'][1],
    #     index_name = index_name,
    #     keyword_index_name = keyword_index_name,
    #     search_type=SearchType.HYBRID
    # )
    # print(store.similarity_search('Apple',k = 1)[0].page_content)






