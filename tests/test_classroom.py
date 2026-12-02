import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from streamlit.testing.v1 import AppTest
from edustat.analysis import METHODS, CHARTS, analyze, figure, read_data
from edustat.store import Store, metrics, checks, current

class Statistics(unittest.TestCase):
    def setUp(self):
        self.df=pd.DataFrame({"x":[1,2,3,None],"y":[3,5,7,2],"team":["A","A","B","B"]})
        self.c=dict(x="x",y="y",chart="Histogram")

    def test_known_results_and_charts(self):
        for i in range(3):
            c=dict(self.c,method=METHODS[i])
            r=analyze(self.df,c)
            self.assertEqual(r["excluded"],1)
            ref=[{"Mean":2,"Median":2,"Minimum":1,"Maximum":3,"Standard deviation":1},{"Pearson r":1,"P-value":0},{"Slope":2,"Intercept":1,"R-squared":1,"P-value":0}][i]
            for k,v in ref.items():
                self.assertAlmostEqual(r["metrics"][k],v)
            if i:
                self.assertTrue(figure(self.df,c).data)
        for chart in CHARTS:
            c={**self.c,"method":METHODS[3],"chart":chart}
            analyze(self.df,c)
            self.assertTrue(figure(self.df,c).data)

    def test_invalid_inputs(self):
        c=dict(self.c,method=METHODS[1])
        for df,cfg in [(self.df,dict(c,x="team")),(self.df,dict(c,x="absent")),(self.df,dict(c,x="y")),(self.df.assign(x=1),c),(self.df.head(2),c)]:
            with self.assertRaises(ValueError):
                analyze(df,cfg)

    def test_files(self):
        raw=io.BytesIO()
        self.df.to_excel(raw,index=False)
        for data,name in [(raw.getvalue(),"a.xlsx"),(self.df.to_csv(index=False).encode(),"a.csv")]:
            pd.testing.assert_frame_equal(read_data(data,name),self.df,check_dtype=False)


class Classroom(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,EDUSTAT_DB=str(Path(tmp)/"db")):
            a=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
            def widget(kind,label):
                return next(w for w in a.get(kind) if w.label==label)
            def click(label):
                widget("button",label).click().run()
                self.assertFalse(a.exception)
            def select(kind,label,value):
                widget(kind,label).set_value(value).run()
                self.assertFalse(a.exception)
            s=Store("demo")
            self.assertEqual(metrics(s),[4,1,3,"25%",1])
            click("Publish Marketing Research assignment")
            select("radio","Demo role switching","Student")
            select("radio","Workspace","Assignments")
            click("Open assignment")
            click("Next")
            click("Next")
            select("selectbox","Response (Y)","Age")
            click("Calculate results")
            click("Back")
            select("selectbox","Response (Y)","Brand_Awareness")
            self.assertTrue(any("outdated" in w.value for w in a.warning))
            click("Undo")
            self.assertEqual(current(s.all("project")[0])["y"],"Age")
            click("Redo")
            click("Restore this configuration")
            click("Calculate results")
            click("Submit assignment")
            self.assertEqual(metrics(s),[4,2,6,"25%",2])
            sub=s.all("submission")[0]
            self.assertTrue(all(checks(s,sub).values()))
            self.assertEqual(len({e["cfg"]["dataset"] for e in sub["log"]}),1)
            select("radio","Demo role switching","Teacher")
            select("radio","Workspace","Assisted Grading")
            widget("number_input","Final grade / 100").set_value(92).run()
            widget("text_area","Feedback").set_value("Good interpretation.").run()
            click("Save assessment")
            self.assertEqual(metrics(s)[-1],1)
            select("radio","Workspace","Teaching Templates")
            click("Save template")
            self.assertEqual(len(s.all("template")),2)
            select("radio","Workspace","Assignment Management")
            click("Publish assignment")
            self.assertEqual(len(s.all("assignment")),3)
            live=Store("classroom")
            with live.db:
                live.put("project",{"id":"keep"})
            click("Reset Demo")
            click("Confirm reset")
            self.assertEqual(metrics(s),[4,1,3,"25%",1])
            self.assertTrue(live.get("project","keep"))
            s.db.close()
            live.db.close()
