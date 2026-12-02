import base64
import hashlib
import json
import math
import os
import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path
from uuid import uuid4
from .analysis import analyze, read_data, METHODS, paired

ROOT = Path(__file__).resolve().parents[1]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, scope):
        self.scope = scope
        path = Path(os.getenv("EDUSTAT_DB", ROOT / "local" / "classroom.sqlite"))
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS records(scope TEXT, kind TEXT, id TEXT, body TEXT, PRIMARY KEY(scope,kind,id))")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if not self.all("student"):
                self.seed()

    def put(self, kind, obj):
        self.db.execute("INSERT OR REPLACE INTO records VALUES(?,?,?,?)", (self.scope,kind,obj["id"],json.dumps(obj,allow_nan=False)))
        return obj

    def all(self, kind):
        return [json.loads(row[0]) for row in self.db.execute("SELECT body FROM records WHERE scope=? AND kind=? ORDER BY rowid DESC",(self.scope,kind))]

    def get(self, kind, key):
        row = self.db.execute("SELECT body FROM records WHERE scope=? AND kind=? AND id=?",(self.scope,kind,key)).fetchone()
        return json.loads(row[0]) if row else None

    def dataset(self, raw, name):
        key = hashlib.sha256(raw + name.lower().split(".")[-1].encode()).hexdigest()
        read_data(raw,name)
        self.put("dataset",dict(id=key,name=name,raw=base64.b64encode(raw).decode()))
        return key

    def frame(self, key):
        d = self.get("dataset",key)
        return read_data(base64.b64decode(d["raw"]),d["name"])

    def seed(self):
        key = self.dataset((ROOT/"data/marketing.csv").read_bytes(),"marketing.csv")
        for i, name in enumerate(["Alex Chen","Mia Wong","Leo Chan","Eva Li"]):
            self.put("student",dict(id=str(i),name=name))
        cfg = dict(dataset=key,method=METHODS[1],x="Advertising_Exposure",y="Brand_Awareness",chart="Histogram")
        template = dict(id="marketing",title="Marketing Research",objectives="Measure and interpret a linear association.",instructions="1. Inspect the survey.\n2. Correlate advertising exposure with brand awareness.\n3. Review the coefficient and submit your result.",cfg=cfg)
        self.put("template",template)
        task = dict(template,id="practice",title="Advertising and brand awareness",deadline=(datetime.now()+timedelta(days=7)).date().isoformat())
        self.put("assignment",task)
        p = project(task["title"],cfg,task["id"])
        calculate(self,p)
        self.put("submission",dict(p,id="practice:1",student="1",time=now(),grade=None,feedback="",synthetic=True))

    def reset(self):
        if self.scope != "demo":
            raise ValueError("Reset is available in Demo Mode.")
        with self.db:
            self.db.execute("DELETE FROM records WHERE scope=?",("demo",))
            self.seed()


def project(title,cfg,assignment=None):
    return dict(id=uuid4().hex,title=title,assignment=assignment,step=1,states=[cfg.copy()],cursor=0,
                log=[dict(time=now(),event="Started project",cfg=cfg.copy())],result=None,result_cfg=None)


def current(p):
    return p["states"][p["cursor"]]


def change(p,cfg,event="Edited settings"):
    if current(p) != cfg:
        p["states"] = p["states"][:p["cursor"]+1]+[cfg.copy()]
        p["cursor"] += 1
    p["log"].append(dict(time=now(),event=event,cfg=cfg.copy()))


def move(p,delta):
    target = p["cursor"]+delta
    if 0 <= target < len(p["states"]):
        p["cursor"]=target
        p["log"].append(dict(time=now(),event="Undo" if delta<0 else "Redo",cfg=current(p).copy()))


def calculate(store,p):
    cfg=current(p)
    p["result"]=analyze(store.frame(cfg["dataset"]),cfg)
    p["result_cfg"]=cfg.copy()
    p["log"].append(dict(time=now(),event="Calculated results",cfg=cfg.copy()))


def checks(store,sub):
    task=store.get("assignment",sub["assignment"])
    goal,cfg=task["cfg"],sub["result_cfg"]
    actual=sub["result"]["metrics"]
    expected=analyze(store.frame(goal["dataset"]),goal)["metrics"]
    variables=(cfg["x"]==goal["x"] and (not paired(goal) or cfg["y"]==goal["y"]))
    if goal["method"]==METHODS[1]:
        variables={cfg["x"],cfg["y"]}=={goal["x"],goal["y"]}
    return {"Required method":cfg["method"]==goal["method"],"Expected variables":variables,
            "Required analysis completed":cfg["dataset"]==goal["dataset"] and cfg["method"]==goal["method"] and variables and (goal["method"]!=METHODS[3] or cfg["chart"]==goal["chart"]),
            "Numerical agreement":actual.keys()==expected.keys() and all(math.isclose(actual[k],v,rel_tol=1e-6,abs_tol=1e-9) for k,v in expected.items())}


def metrics(s):
    total=len(s.all("student")); possible=total*len(s.all("assignment")); subs=s.all("submission")
    return [total,len(subs),possible-len(subs),f"{len(subs)/possible:.0%}" if possible else "0%",sum(v["grade"] is None for v in subs)]
