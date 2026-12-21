"""Control tests. Every answer used by these tests is fabricated in memory for software testing."""
import unittest, tempfile, copy
from calculations import *
class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sets=verified_inputs()
        cls.f=groups(cls.sets)
    def test_grading(self):
        def g(text):
            return grade(text,["KED142"],["KED142","PYR731","QBT210"],["PYR731"])["bin"]
        for text,expected in [("\n the ked142.","right"),("PYR731\nKED142","stale"),
                ("QBT210","other_locker"),("tag KED142","right_code_other_form"),
                ("","no_answer"),("QBT211","not_passage_code")]:
            self.assertEqual(g(text),expected)
    def test_wrong_gold(self):
        x=rows_for(self.sets,0,BASE)[0].copy()
        x["golds"]=["wrong"]
        with self.assertRaises(ValueError): features(x)
    def test_missing_raw(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError): read_raw(Path(td),self.sets)
    def test_wrong_count(self):
        d=recorded()
        d["pairs"][0][1]+=1
        with self.assertRaises(ValueError): tables(d,self.f)
    def test_bad_bin(self):
        d=recorded()
        next(iter(next(iter(d["bins"]["distance"].values())).values()))[1]+=1
        with self.assertRaises(ValueError): tables(d,self.f)
    def test_artificial_perfect_and_replay_failure(self):
        out={k:{} for k in NAMES+[REPLAY]}
        for k in out:
            for s in range(8):
                for it in rows_for(self.sets,s,k):
                    text=it["golds"][0]
                    x=dict(it,r=int((BASE if k==REPLAY else k)[1]),output_text=text,
                        output_ids=[1],finish_reason="stop",prompt_tokens=1,gen_tokens=1,
                        grade=grade(text,it["golds"],it["codes"],it["stale"]))
                    out[k][it["id"]]=grade_one(x,it,x["r"])
        trial=rescore(out,self.f)
        self.assertEqual(list(trial["total"].values()),[1000]*4)
        self.assertNotEqual(trial,recorded())
        next(iter(out[REPLAY].values()))[3].append(2)
        with self.assertRaises(ValueError): rescore(out,self.f)
if __name__=="__main__":
    unittest.main()
