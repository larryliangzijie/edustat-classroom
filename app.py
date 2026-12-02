from pathlib import Path
from datetime import date
from uuid import uuid4
import pandas as pd
import streamlit as st
from edustat.language import ZH, result_note
from edustat.analysis import METHODS, CHARTS, GUIDES, analyze, figure, paired, read_data
from edustat.store import Store, project, current, change, move, calculate, checks, metrics, now

st.set_page_config(page_title="EduStat · Classroom",page_icon="📊",layout="wide")
st.html(Path(__file__).parent / "edustat" / "style.css")
ss=st.session_state
with st.sidebar:
    language = st.radio("Language / 语言", ["English", "中文"], horizontal=True, key="language")
    chinese = language == "中文"

    def tr(text):
        return ZH.get(text, text) if chinese else text

    st.title(tr("◈ EduStat"))
    st.caption(tr("MUST  /  School of Business"))
    demo=st.toggle(tr("Demo Mode"),value=True,key="demo_mode")
    scope="demo" if demo else "classroom"
    role=st.radio(tr("Demo role switching"),["Teacher","Student"],index=["Teacher","Student"].index(ss.get("active_role","Teacher")),format_func=tr,key="role_"+language,horizontal=True)
    ss.active_role=role
    st.caption(tr("Shared demo identities · No authentication"))
    pages=(["Teaching Dashboard","Teaching Templates","Assignment Management","Student Submissions","Assisted Grading"] if role=="Teacher" else ["Dashboard","New Analysis","My Projects","Assignments","Analysis History"])
    nav=f"nav_{scope}_{role}"
    saved_nav=nav+"_saved"
    nav=nav+"_"+language
    if ss.get("jump") in pages:
        ss[nav]=ss.pop("jump")
    page=st.radio(tr("Workspace"),pages,index=pages.index(ss.get(saved_nav,pages[0])),format_func=tr,key=nav)
    ss[saved_nav]=page
    if demo and st.button(tr("Reset Demo")):
        ss.confirm=True
    if demo and ss.get("confirm"):
        st.warning(tr("Restore the synthetic demo class and clear its projects and grades?"))
        if st.button(tr("Confirm reset")):
            demo_store=Store("demo")
            try:
                demo_store.reset()
            finally:
                demo_store.db.close()
            for name in list(ss):
                if name != "language":
                    del ss[name]
            st.rerun()
        if st.button(tr("Cancel reset")):
            ss.confirm=False
            st.rerun()

s=Store(scope)
pid="project_"+scope
base=s.get("template","marketing")
student="0"
st.caption(f"{tr('DEMO CLASS' if demo else 'CLASSROOM')}   /   {tr(role)}工作区" if chinese else f"{'DEMO CLASS' if demo else 'CLASSROOM'}   /   {role.upper()} WORKSPACE")
st.title(tr(page))
if ss.get("notice"):
    st.success(tr(ss.pop("notice")))


def save(kind,obj):
    with s.db:
        s.put(kind,obj)


def go(dest,notice=None):
    ss.jump=dest
    if notice:
        ss.notice=notice
    st.rerun()


def start(task=None):
    cfg=(task or base)["cfg"]
    p=project(task["title"] if task else "Marketing analysis",cfg,task["id"] if task else None)
    save("project",p)
    ss[pid]=p["id"]
    go("New Analysis")


def pick(label,options,value,key):
    return st.selectbox(tr(label),options,format_func=tr if options in (METHODS,CHARTS) else str,index=options.index(value) if value in options else 0,key=key+language)


def preview(df):
    st.caption(f"{len(df)} 条观测 · {df.shape[1]} 个变量 · {int(df.isna().sum().sum())} 个缺失值" if chinese else tr(f"{len(df)} observations   ·   {df.shape[1]} variables   ·   {int(df.isna().sum().sum())} missing values"))
    st.dataframe(df.head(8),hide_index=True)
    with st.expander(tr("Variable types and missing values")):
        st.dataframe(pd.DataFrame({tr("Variable"):df.columns,tr("Type"):df.dtypes.astype(str).values,tr("Missing"):df.isna().sum().values}),hide_index=True)


def upload(key):
    f=st.file_uploader(tr("Upload CSV or XLSX"),type=["csv","xlsx"],key=key)
    if f:
        try:
            raw=f.getvalue()
            with s.db:
                return s.dataset(raw,f.name)
        except Exception as e:
            st.error(f"无法读取文件。{tr(str(e))}" if chinese else f"Could not read this file. {e}")


def variables(df,c,key):
    c=c.copy()
    if c["method"]==METHODS[3]:
        c["chart"]=pick("Chart",CHARTS,c["chart"],key+"chart")
    c["x"]=pick("Predictor (X)" if paired(c) else "Variable",list(df),c["x"],key+"x")
    if paired(c):
        c["y"]=pick("Response (Y)",list(df),c["y"],key+"y")
    return c


def result(p):
    cfg=p["result_cfg"]
    r=p["result"]
    st.subheader(tr(cfg["method"]))
    st.write(result_note(cfg,r) if chinese else r["note"])
    st.dataframe(pd.DataFrame({tr("Measure"):[tr(k) for k in r["metrics"]],tr("Value"):[f"{v:.8g}" for v in r["metrics"].values()]}),hide_index=True)
    st.caption(f"因所选变量存在缺失值或非有限值，已排除 {r['excluded']} 行。" if chinese else tr(f"{r['excluded']} rows excluded for missing or non-finite values in selected variables."))
    fig=figure(s.frame(cfg["dataset"]),cfg)
    if fig is not None:
        if chinese:
            for axis in (fig.layout.xaxis,fig.layout.yaxis):
                if axis.title.text in ("count","Count"):
                    axis.title.text="频数"
        st.plotly_chart(fig,width="stretch")


def history(p):
    events=p["log"]
    idx=st.selectbox(tr("Saved configuration"),range(len(events)-1,-1,-1),format_func=lambda i:f"{i+1}. {tr(events[i]['event'])} · {events[i]['time']}",key="hist"+p["id"])
    st.json(events[idx]["cfg"],expanded=False)
    if st.button(tr("Restore this configuration")):
        change(p,events[idx]["cfg"],"Restored configuration")
        p["step"]=3
        save("project",p)
        ss[pid]=p["id"]
        go("New Analysis")


def workflow():
    p=s.get("project",ss.get(pid,""))
    if not p:
        start()
    c=current(p)
    step=p["step"]
    st.subheader(tr(p["title"]))
    labels=["Import data","Select method","Select variables","View results"]
    st.progress(step/4,text=f"第 {step} 步，共 4 步 · {tr(labels[step-1])}" if chinese else f"Step {step} of 4  ·  {labels[step-1]}")
    key=f"{scope}_{p['id']}_{len(p['log'])}"
    df=s.frame(c["dataset"])
    if p["result"] and c!=p["result_cfg"]:
        st.warning(tr("Previous result is outdated. Recalculate with the current settings."))
    if step==1:
        st.write(tr("Dataset"),s.get("dataset",c["dataset"])["name"])
        if not p["assignment"]:
            d=upload("upload"+p["id"])
            if d and d!=c["dataset"] and st.button(tr("Use uploaded dataset")):
                cfg=dict(c,dataset=d)
                cols=list(s.frame(d))
                cfg.update(x=cols[0],y=cols[-1])
                change(p,cfg,"Changed dataset")
                save("project",p)
                st.rerun()
        preview(df)
    elif step in (2,3):
        new=c.copy()
        if step==2:
            new["method"]=pick("Statistical method",METHODS,c["method"],key+"method")
            st.info(tr(GUIDES[METHODS.index(new["method"])]))
        else:
            new=variables(df,c,key)
        if new!=c:
            change(p,new)
            save("project",p)
            st.rerun()
    elif p["result"]:
        result(p)
    a,b,d,e=st.columns(4)
    if a.button(tr("Back"),disabled=step==1):
        p["step"]-=1
        save("project",p)
        st.rerun()
    if step<4 and b.button(tr("Calculate results" if step==3 else "Next"),type="primary"):
        try:
            if step==3:
                calculate(s,p)
            p["step"]+=1
            save("project",p)
            st.rerun()
        except (ValueError,ArithmeticError) as err:
            st.error(tr(str(err)))
    if d.button(tr("Undo"),disabled=p["cursor"]==0):
        move(p,-1)
        save("project",p)
        st.rerun()
    if e.button(tr("Redo"),disabled=p["cursor"]==len(p["states"])-1):
        move(p,1)
        save("project",p)
        st.rerun()
    if step==4 and c!=p["result_cfg"] and st.button(tr("Edit variables")):
        p["step"]=3
        save("project",p)
        st.rerun()
    if step==4 and p["assignment"] and st.button(tr("Submit assignment"),type="primary",disabled=c!=p["result_cfg"]):
        save("submission",dict(p,id=p["assignment"]+":"+student,student=student,time=now(),grade=None,feedback="",synthetic=False))
        go("Assignments","Assignment submitted for teacher review.")
    with st.expander(tr("Analysis history")):
        history(p)


def tasklist():
    for t in s.all("assignment"):
        with st.container(border=True):
            st.subheader(tr(t["title"]))
            st.write(tr(t["instructions"]))
            st.caption(f"{tr('Due')} {t['deadline']} · {tr(t['cfg']['method'])}")
            sub=s.get("submission",t["id"]+":"+student)
            if sub:
                st.write(tr("Submitted · Awaiting review" if sub["grade"] is None else f"{tr('Grade')}: {sub['grade']}/100 · {sub['feedback']}"))
            if st.button(tr("Open assignment"),key=t["id"]):
                old=next((p for p in s.all("project") if p["assignment"]==t["id"]),None)
                if old:
                    ss[pid]=old["id"]
                    go("New Analysis")
                start(t)


def template_editor(assignment):
    ts=s.all("template")
    t=st.selectbox(tr("Source template" if assignment else "Teaching template"),ts,format_func=lambda t:tr(t["title"]))
    action="Publish assignment" if assignment else st.radio(tr("Template action"),["Duplicate template","Edit template","Create template"],format_func=tr,key="template_action",horizontal=True)
    key=scope+t["id"]+action
    fresh=action=="Create template"
    title=st.text_input(tr("Title"),"" if fresh else t["title"]+(" · copy" if action=="Duplicate template" else ""),key=key+"title")
    obj=st.text_area(tr("Learning objectives"),"" if fresh else t["objectives"],key=key+"obj")
    instructions=st.text_area(tr("Step-by-step instructions"),"" if fresh else t["instructions"],key=key+"ins")
    cfg=t["cfg"].copy()
    if not assignment:
        d=upload(key+"file")
        if d:
            cfg["dataset"]=d
    st.caption(tr("Dataset")+" · "+s.get("dataset",cfg["dataset"])["name"])
    cfg["method"]=pick("Required method" if assignment else "Suggested method",METHODS,cfg["method"],key+"method")
    cfg=variables(s.frame(cfg["dataset"]),cfg,key+cfg["dataset"])
    due=st.date_input(tr("Deadline"),date.today(),key=key+"due") if assignment else None
    if st.button(tr(action if assignment else "Save template"),type="primary"):
        try:
            if not all(x.strip() for x in [title,obj,instructions]):
                raise ValueError("Enter a title, objectives and instructions.")
            analyze(s.frame(cfg["dataset"]),cfg)
            rec=dict(id=t["id"] if action=="Edit template" else uuid4().hex,title=title.strip(),objectives=obj,instructions=instructions,cfg=cfg)
            if assignment:
                rec["deadline"]=due.isoformat()
            save("assignment" if assignment else "template",rec)
            go(page,"Assignment published." if assignment else "Template saved.")
        except ValueError as err:
            st.error(tr(str(err)))


def review():
    subs=s.all("submission")
    if not subs:
        st.info(tr("No submissions yet."))
        return
    names={r["id"]:r["name"] for r in s.all("student")}
    sub=st.selectbox(tr("Submission"),subs,format_func=lambda x:f"{tr(x['title'])} · {names[x['student']]}"+(" · "+tr("Synthetic example") if x["synthetic"] else ""))
    st.caption(tr("Submitted")+" "+sub["time"])
    result(sub)
    with st.expander(tr("Submitted configuration and history")):
        st.json(sub["log"])
    st.subheader(tr("Automatic checks"))
    for label,passed in checks(s,sub).items():
        st.write(tr("✓ Pass" if passed else "✗ Check")+" · "+tr(label))
    st.subheader(tr("Teacher assessment"))
    st.caption(tr("Review interpretation and reasoning yourself. These checks compare method, variables and calculated values."))
    grade=st.number_input(tr("Final grade / 100"),0,100,sub["grade"],key=scope+sub["id"]+"grade")
    feedback=st.text_area(tr("Feedback"),sub["feedback"],key=scope+sub["id"]+"feedback")
    if st.button(tr("Save assessment"),disabled=grade is None):
        save("submission",dict(sub,grade=grade,feedback=feedback))
        st.success(tr("Teacher assessment saved."))


try:
    if page=="Teaching Dashboard":
        st.write(tr("Track assignment progress across your marketing research class."))
        for col,icon,label,value in zip(st.columns(5),["group","assignment_turned_in","schedule","donut_large","rate_review"],["Students","Submitted","Pending","Completion","Need review"],metrics(s)):
            col.metric(f":material/{icon}: {tr(label)}",value)
        course, activity = st.columns([1.35, 1])
        with course.container(key="course"):
            st.subheader(tr("Marketing Research"))
            st.write(tr(base["objectives"]))
            if st.button(tr("Publish Marketing Research assignment"),type="primary"):
                save("assignment",dict(base,id=uuid4().hex,deadline=date.today().isoformat()))
                go(page,"Marketing Research published. Switch to Student and open Assignments.")
        with activity.container(key="activity"):
            st.subheader(tr("Class activity"))
            for r in s.all("submission")[:5]:
                st.write(tr(f"{s.get('student',r['student'])['name']}{ ' 提交了 ' if chinese else ' submitted ' }{tr(r['title'])}"+(" · "+tr("Synthetic example") if r["synthetic"] else "")))
    elif page=="Teaching Templates":
        template_editor(False)
    elif page=="Assignment Management":
        st.subheader(tr("Published assignments"))
        st.dataframe([{tr("Assignment"):tr(t["title"]),tr("Due"):t["deadline"],tr("Submitted"):sum(v["assignment"]==t["id"] for v in s.all("submission"))} for t in s.all("assignment")],hide_index=True)
        st.subheader(tr("Create from a template"))
        template_editor(True)
    elif page in ["Student Submissions","Assisted Grading"]:
        review()
    elif page=="Dashboard":
        st.subheader(tr("Welcome, Alex"))
        st.write(tr("Explore your survey data or continue a class assignment."))
        if st.button(tr("Start a new analysis"),type="primary"):
            start()
        st.subheader(tr("Your assignments"))
        tasklist()
    elif page=="Assignments":
        tasklist()
    elif page=="New Analysis":
        workflow()
    else:
        if page=="My Projects" and st.button(tr("Start a new analysis"),type="primary"):
            start()
        projects=s.all("project")
        if projects:
            p=st.selectbox(tr("Project"),projects,format_func=lambda p:tr(p["title"])+" · "+p["id"][:6])
            if page=="Analysis History":
                history(p)
            elif st.button(tr("Resume project")):
                ss[pid]=p["id"]
                go("New Analysis")
        else:
            st.info(tr("Start an analysis to see your saved projects here."))
finally:
    s.db.close()
