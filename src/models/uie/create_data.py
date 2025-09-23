from datasync.utils import MysqlReader,Neo4jWriter
from bs4 import BeautifulSoup
import html

def html_content_parser(str_html):
    unescaped_html = html.unescape(str_html)
    soup = BeautifulSoup(unescaped_html, 'html.parser')
    return soup.get_text(separator='', strip=True)

def create_course_data():
    mysql_reader = MysqlReader()
    sql = '''
        select id, course_introduce
        from course_info
    '''
    spu_desc = mysql_reader.read(sql)
    descs = [item['course_introduce'] for item in spu_desc]
    print(descs)
    with open('./data/raw/course_introduce.txt', 'w', encoding='utf-8') as file:
        for item in descs:
            # 将每个元素转换为字符串并写入，添加换行符
            file.write(f"{item}\n")
    # print(f"成功将 {len(data_list)} 行数据保存到 {file_path}")
def create_chapter_data():
    mysql_reader = MysqlReader()
    sql = '''
        select id, chapter_name
        from chapter_info
    '''
    spu_desc = mysql_reader.read(sql)
    descs = [item['chapter_name'] for item in spu_desc]
    print(descs)
    with open('./data/raw/chapter_name.txt', 'w', encoding='utf-8') as file:
        for item in descs:
            # 将每个元素转换为字符串并写入，添加换行符
            file.write(f"{item}\n")
    # print(f"成功将 {len(data_list)} 行数据保存到 {file_path}")
def create_question_data():
    mysql_reader = MysqlReader()
    sql = '''
        select id, question_txt
        from test_question_info
    '''
    spu_desc = mysql_reader.read(sql)
    descs = [item['question_txt'] for item in spu_desc]
    new_descs = []
    for item in descs:
        new = html_content_parser(item)
        if len(new)<=5:
            continue
        new_descs.append(new)
    print(new_descs)
    with open('./data/raw/question_txt.txt', 'w', encoding='utf-8') as file:
        for item in new_descs:
            # 将每个元素转换为字符串并写入，添加换行符
            file.write(f"{item}\n")
    # print(f"成功将 {len(data_list)} 行数据保存到 {file_path}")

if __name__ == '__main__':
    # create_course_data()
    # create_chapter_data()
    # test = '<p>&lt;p&gt;&lt;strong&gt;下面哪些函数是public void aMethod(){...}的重载函数?&lt;/strong&gt;&lt;/p&gt;</p>'
    # print(html_content_parser(test))
    create_question_data()