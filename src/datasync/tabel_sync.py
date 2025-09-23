from datasync.utils import MysqlReader, Neo4jWriter


class TableSynchronizer:
    def __init__(self):
        self.mysql_reader = MysqlReader()
        self.neo4j_writer = Neo4jWriter()
        self.prices = []
        self.teachers = []
    # def create_base_category_info_node(self): #技术方向
    #     sql = '''
    #         select id , category_name as name
    #         from base_category_info
    #         '''
    #     properties = self.mysql_reader.read(sql)
    #     self.neo4j_writer.write_nodes('技术方向',properties)
    def create_base_subject_info_node(self):
        sql = '''
            select id , subject_name as name
            from base_subject_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('学科',properties)
    def create_course_info_node(self):
        sql = '''
            select id , course_name as name
            from course_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('课程',properties)
    def create_chapter_info_node(self):
        sql = '''
            select id , chapter_name as name
            from chapter_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('章节',properties)
    def create_teacher_info_node(self):
        sql = '''
            select distinct teacher as name
            from course_info 
            
            '''
        teachers = self.mysql_reader.read(sql)
        for index,teacher in enumerate(teachers):
            teacher['id'] = index
            teachers[index] = teacher
        self.teachers = teachers
        self.neo4j_writer.write_nodes('教师',teachers)

    def create_origin_price_info_node(self):
        sql = '''
            select distinct origin_price as name
            from course_info 
            '''
        origin_prices = self.mysql_reader.read(sql)
        for index, teacher in enumerate(origin_prices):
            teacher['name'] = str(teacher['name'])
            teacher['id'] = index
            origin_prices[index] = teacher
        self.prices=origin_prices
        print(self.prices)
        self.neo4j_writer.write_nodes('价格', origin_prices)
    def create_video_info_node(self):
        sql = '''
            select id , video_name as name
            from video_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('视频',properties)
    def create_test_paper_node(self):
        sql = '''
            select id , paper_title as name
            from test_paper
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('试卷',properties)
    def create_test_question_info_node(self):
        sql = '''
            select id , question_txt as name
            from test_question_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('题目',properties)
    def create_knowledge_point_node(self):
        sql = '''
            select id , point_txt as name
            from knowledge_point
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('知识点',properties)


    # def create_base_category_with_base_subject(self):
    #     sql = '''
    #         select id as start_id, category_id as end_id
    #         from base_subject_info'''
    #     properties = self.mysql_reader.read(sql)
    #     self.neo4j_writer.write_relations('属于','学科','技术方向',properties)
    def create_base_subject_with_course(self):
        sql = '''
            select id as start_id, subject_id as end_id
            from course_info'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('属于','课程','学科',properties)
    def create_teacher_with_course(self):
        sql = '''
            select id as start_id, teacher as end_id
            from course_info'''
        properties = self.mysql_reader.read(sql)
        for index,price in enumerate(properties):
            for dict in self.teachers:
                if dict['name'] == str(price['end_id']):
                    price['end_id'] = dict['id']
        self.neo4j_writer.write_relations('拥有','课程','教师',properties)
    def create_origin_price_with_course(self):
        sql = '''
            select id as start_id, origin_price as end_id
            from course_info'''
        properties = self.mysql_reader.read(sql)
        for index,price in enumerate(properties):
            for dict in self.prices:
                if dict['name'] == str(price['end_id']):
                    price['end_id'] = dict['id']
        self.neo4j_writer.write_relations('拥有','课程','价格',properties)

    def create_course_with_chapter(self):
        sql = '''
            select id as start_id, course_id as end_id
            from chapter_info'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('属于', '章节', '课程', properties)
    def create_video_with_chapter(self):
        sql = '''
            select id as start_id, chapter_id as end_id
            from video_info'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('属于', '视频', '章节', properties)
    def create_test_paper_with_course(self):
        sql = '''
            select id as end_id, course_id as start_id
            from test_paper'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('拥有', '课程', '试卷', properties)
    def create_test_question_with_test_paper(self):
        sql = '''
        select paper_id as start_id, question_id as end_id
        from test_paper_question'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('拥有', '试卷', '题目', properties)
    def create_knowledge_point_with_test_question(self):
        sql = '''
        select question_id as start_id, id as end_id
        from test_point_question'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('拥有', '题目', '知识点', properties)

    def create_knowledge_point_with_course(self):
        sql = '''
        SELECT 
        tpq.point_id as end_id, 
        tqi.course_id as start_id
        FROM test_point_question tpq
        INNER JOIN test_question_info tqi ON tpq.question_id = tqi.id
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('拥有', '课程', '知识点', properties)
    def create_question_with_course(self):
        sql = '''
        SELECT 
        id as end_id, course_id as start_id
        FROM test_question_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('拥有', '课程', '题目', properties)
    def create_user_info_node(self):
        sql = '''
            select id , real_name as name
            from user_info
            '''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_nodes('学生',properties)
    def create_user_with_course(self):
        sql = '''
            select user_id as start_id , course_id as end_id
            from favor_info'''
        properties = self.mysql_reader.read(sql)
        self.neo4j_writer.write_relations('收藏','学生','课程',properties)
    def create_test_question_with_user(self):
        sql = '''
        select user_id as start_id, question_id as end_id,is_correct
        from test_exam_question
        '''
        properties = self.mysql_reader.read(sql)
        for index,p in enumerate(properties):
            if p['is_correct'] == '1':
                p['is_correct'] = '正确'
            else: p['is_correct'] = '错误'
            properties[index] = p
        print(properties)
        cypher = '''
            UNWIND $batch AS item
            MATCH (a:学生 {id: item.start_id}), (b:题目 {id: item.end_id})
            MERGE (a)-[r:回答]->(b)
            SET r.is_correct = item.is_correct
            '''
        self.neo4j_writer.driver.execute_query(cypher,batch=properties)


if __name__ == '__main__':
    t = TableSynchronizer()

    # t.create_base_category_info_node()
    # t.create_base_subject_info_node()
    # t.create_course_info_node()
    # t.create_chapter_info_node()
    # t.create_teacher_info_node()
    # t.create_origin_price_info_node()
    # t.create_video_info_node()
    # t.create_test_paper_node()
    # t.create_test_question_info_node()
    # t.create_knowledge_point_node()

    # t.create_base_category_with_base_subject()
    # t.create_base_subject_with_course()
    # t.create_teacher_with_course()
    # t.create_origin_price_with_course()
    # t.create_course_with_chapter()
    # t.create_video_with_chapter()
    # t.create_test_paper_with_course()
    # t.create_test_question_with_test_paper()
    # t.create_knowledge_point_with_test_question()
    # t.create_knowledge_point_with_course()
    t.create_question_with_course()
    #
    # t.create_user_info_node()
    # t.create_user_with_course()
    # t.create_test_question_with_user()