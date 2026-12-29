import sqlite3, unittest, json
from prep_review import topic_context

class PrepReview(unittest.TestCase):
    def test_pins_and_bounds(self):
        db=sqlite3.connect(':memory:')
        try:
            db.execute('create table studies(id text,doc text)')
            db.execute('create table edges(src text,dst text,kind text)')
            ids=['R22','F-R22-1','F-R22-2','A-R22-ONE','A-R22-REV','A-R220-ONE']
            rows=[dict(id=i,title=i,status='修订' if 'REV' in i else '研究') for i in ids]
            db.executemany('insert into studies values(?,?)',[(v['id'],json.dumps(v)) for v in rows])
            db.execute("insert into edges values('F-R22-1','A-R22-ONE','定理演化')")
            records,ideas=topic_context(db,'R22',rows,[{'study':'F-R22-1'}],4)
            self.assertEqual([v['id'] for v in records],['R22','A-R22-REV','F-R22-1','F-R22-2'])
            self.assertEqual(ideas[0]['check_successors'],['A-R22-ONE'])
            self.assertEqual(topic_context(db,'关键词',rows,[],3)[0],rows)
        finally:db.close()
