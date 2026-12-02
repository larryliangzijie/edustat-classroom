"""Chinese interface copy. English labels also serve as stable storage identifiers."""
from .analysis import METHODS, CHARTS, GUIDES

ZH = dict(zip(METHODS + CHARTS + GUIDES, [
    "描述统计","皮尔逊相关分析","简单线性回归","数据可视化","直方图","条形图","散点图","箱线图",
    "概括一个数值变量的集中趋势、离散程度与取值范围。","衡量两个数值变量之间线性关系的方向和强度。",
    "估计预测变量增加时，响应变量的平均值如何变化。","观察数值分布、统计类别频数，或比较两项测量值。"
]))
for line in """MUST  /  School of Business|澳门科技大学 / 商学院
Demo Mode|演示模式
Demo role switching|演示身份切换
Teacher|教师
Student|学生
Shared demo identities · No authentication|演示角色共用身份，无需登录
Workspace|工作区
Teaching Dashboard|教学概览
Teaching Templates|教学模板
Assignment Management|作业管理
Student Submissions|学生提交记录
Assisted Grading|辅助评分
Dashboard|学习概览
New Analysis|新建分析
My Projects|我的项目
Assignments|作业
Analysis History|分析历史
Analysis history|分析历史
Reset Demo|重置演示
Restore the synthetic demo class and clear its projects and grades?|恢复模拟班级并清除其中的项目和成绩？
Confirm reset|确认重置
Cancel reset|取消重置
DEMO CLASS|演示班级
CLASSROOM|课堂
Variable types and missing values|变量类型与缺失值
Variable|变量
Type|类型
Missing|缺失数
Upload CSV or XLSX|上传 CSV 或 XLSX 文件
Chart|图表
Predictor (X)|预测变量（X）
Response (Y)|响应变量（Y）
Measure|统计量
Value|数值
Saved configuration|已保存的配置
Restore this configuration|恢复此配置
Import data|导入数据
Select method|选择方法
Select variables|选择变量
View results|查看结果
Previous result is outdated. Recalculate with the current settings.|设置已更改，请重新计算以更新结果。
Dataset|数据集
Use uploaded dataset|使用已上传的数据集
Statistical method|统计方法
Back|上一步
Next|下一步
Calculate results|计算结果
Undo|撤销
Redo|重做
Edit variables|编辑变量
Submit assignment|提交作业
Assignment submitted for teacher review.|作业已提交，等待教师评阅。
Open assignment|打开作业
Submitted · Awaiting review|已提交 · 等待评阅
Source template|来源模板
Teaching template|教学模板
Template action|模板操作
Duplicate template|复制模板
Edit template|编辑模板
Create template|新建模板
Title|标题
Learning objectives|学习目标
Step-by-step instructions|分步说明
Required method|指定方法
Suggested method|建议方法
Deadline|截止日期
Publish assignment|发布作业
Save template|保存模板
Enter a title, objectives and instructions.|请填写标题、学习目标和分步说明。
Assignment published.|作业已发布。
Template saved.|模板已保存。
No submissions yet.|暂无提交记录。
Submission|提交记录
Submitted configuration and history|提交的配置与分析历史
Automatic checks|自动检查
Expected variables|指定变量
Required analysis completed|已完成指定分析
Numerical agreement|数值一致性
Teacher assessment|教师评定
Review interpretation and reasoning yourself. These checks compare method, variables and calculated values.|系统核对方法、变量和计算结果。请教师评阅学生的解释与推理。
Final grade / 100|最终成绩（满分 100）
Feedback|评语
Save assessment|保存评分
Teacher assessment saved.|教师评分已保存。
Track assignment progress across your marketing research class.|查看市场调研课程的作业进度。
Students|学生人数
Submitted|已提交
Pending|待提交
Completion|完成率
Need review|待评阅
Marketing Research|市场调研
Marketing analysis|营销分析
Advertising and brand awareness|广告与品牌认知
Measure and interpret a linear association.|衡量并解释变量间的线性关联。
Publish Marketing Research assignment|发布市场调研作业
Marketing Research published. Switch to Student and open Assignments.|市场调研作业已发布。请切换到学生身份，打开「作业」。
Class activity|课堂动态
Published assignments|已发布的作业
Assignment|作业
Due|截止日期
Create from a template|从模板创建
Welcome, Alex|欢迎，Alex
Explore your survey data or continue a class assignment.|探索问卷数据，或继续完成课堂作业。
Start a new analysis|开始新分析
Your assignments|我的作业
Project|项目
Resume project|继续项目
Start an analysis to see your saved projects here.|开始一次分析后，即可在此查看已保存的项目。
Started project|创建项目
Edited settings|修改设置
Calculated results|计算结果
Changed dataset|更换数据集
Restored configuration|恢复配置
Sample size|样本量
Mean|平均值
Median|中位数
Standard deviation|标准差
Minimum|最小值
Maximum|最大值
Pearson r|皮尔逊相关系数
P-value|P 值
Intercept|截距
Slope|斜率
R-squared|决定系数 R²
Choose a CSV or XLSX file.|请选择 CSV 或 XLSX 文件。
The file needs column headings and at least one observation.|文件需包含列标题和至少一条观测记录。
Use a unique name for each column.|每列应使用唯一的名称。
Choose an available analysis.|请选择可用的分析方法。
Choose two different variables.|请选择两个不同的变量。
Select a column from the current dataset.|请从当前数据集中选择一列。
This method requires numeric variables.|此方法需要数值型变量。
Too few complete observations. Choose another variable or dataset.|完整观测记录不足，请更换变量或数据集。
Both variables must vary across observations.|两个变量都需要包含不同的观测值。
The values exceed the numerical range for this calculation.|输入值超出此次计算的数值范围。
Each bar counts observations in a numeric interval.|每根柱子表示一个数值区间内的观测数量。
Each bar counts observations with the same value.|每根柱子表示具有相同取值的观测数量。
Each point represents one complete pair of observations.|每个点代表一对完整的观测值。
The box spans the middle half of the observations. The line inside marks the median.|箱体覆盖中间 50% 的观测值，箱内横线表示中位数。
✓ Pass|✓ 通过
✗ Check|✗ 需核查
Synthetic example|模拟示例
Grade|成绩""".splitlines():
    en, zh = line.split("|",1)
    ZH[en] = zh

ZH["1. Inspect the survey.\n2. Correlate advertising exposure with brand awareness.\n3. Review the coefficient and submit your result."] = "1. 检查问卷数据。\n2. 分析广告曝光与品牌认知之间的相关性。\n3. 查看相关系数并提交结果。"


def result_note(cfg, result):
    m, x, y = cfg["method"], cfg["x"], cfg["y"]
    values = result["metrics"]
    if m == METHODS[0]:
        return f"{x} 的平均值为 {values['Mean']:.4g}，至少一半的观测值小于或等于中位数 {values['Median']:.4g}。"
    if m == METHODS[1]:
        r = values["Pearson r"]
        direction = "正相关" if r > 0 else "负相关" if r < 0 else "零相关"
        return f"两个变量呈线性{direction}（r = {r:.4g}）。相关性本身不能证明因果关系。"
    if m == METHODS[2]:
        return f"{x} 每增加一个单位，{y} 的估计变化为 {values['Slope']:.4g} 个单位。拟合直线解释了 {values['R-squared']:.1%} 的观测变异。"
    return ZH.get(result["note"],result["note"])
