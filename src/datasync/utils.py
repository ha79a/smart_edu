import pymysql
from neo4j import GraphDatabase
from pymysql.cursors import DictCursor

from configuration import config

class MysqlReader:
    def __init__(self):
        self.conn = pymysql.connect(**config.MYSQL_CONFIG)
        self.cursor = self.conn.cursor(DictCursor)

    def read(self,sql):
        self.cursor.execute(sql)
        return self.cursor.fetchall()

class Neo4jWriter:
    def __init__(self):
        self.driver = GraphDatabase.driver(**config.NEO4J_CONFIG)
    def write_nodes(self,label:str, properties:list[dict]):
        cypher = f'''
            UNWIND $batch AS item
            MERGE (n:{label} {{id: item.id,name: item.name}})
            '''
        self.driver.execute_query(cypher, batch=properties)
    def write_relations(self,type:str, start_label,end_label, relations:list[dict]):
        cypher = f'''
            UNWIND $batch AS item
            MATCH (a:{start_label} {{id: item.start_id}}), (b:{end_label} {{id: item.end_id}})
            MERGE (a)-[:{type}]->(b)
            '''
        self.driver.execute_query(cypher, batch=relations)


