from datetime import datetime, timezone
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="AI Growth Agent API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

contents, leads, alerts, publishes = {}, {}, [], []
now = lambda: datetime.now(timezone.utc).isoformat()

class Brief(BaseModel):
    name: str = Field(min_length=2)
    industry: str = "通用行业"
    audience: str = "潜在客户"
    offer: str = "了解产品方案"

class LeadIn(BaseModel):
    name: str
    company: str = ""
    source: str = "自媒体"
    need: str = ""
    consent_to_contact: bool = False

class AdMetric(BaseModel):
    campaign: str
    platform: str = "douyin"
    spend: float = Field(ge=0)
    leads: int = Field(ge=0)
    conversions: int = Field(ge=0)
    cpl_target: float = Field(gt=0)
    spend_daily_limit: float = Field(gt=0)

@app.get("/api/health")
def health():
    return {"status":"ok","service":"ai-growth-agent"}

@app.get("/api/dashboard")
def dashboard():
    return {"content_drafts":len(contents),"leads":len(leads),"publish_jobs":len(publishes),"open_alerts":len(alerts),"recent_alerts":alerts[:5],"recent_leads":list(leads.values())[-5:][::-1]}

@app.post("/api/content/generate")
def generate(brief: Brief):
    b = brief.model_dump()
    item = {"id":str(uuid4())[:8],"campaign":b["name"],"title":f'{b["industry"]}企业提升获客效率，可以先做好这三件事',"hook":f'如果你正在负责{b["industry"]}企业增长，这个问题值得关注。',"script":f'很多{b["industry"]}企业做内容营销时，容易陷入只追求发布数量的误区。第一，明确目标客户和真实需求；第二，把专业经验转化为持续内容；第三，用数据复盘内容表现。这套方法适合{b["audience"]}。',"cta":f'想了解{b["offer"]}，欢迎通过企业微信联系团队。',"platform_versions":{"douyin":"短视频：痛点开场、三条建议、合规 CTA。","xiaohongshu":"图文：标题、分点经验、案例与主页联系入口。","wechat_channels":"视频号：专业讲解建立信任，引导用户自愿联系。"},"status":"draft","created_at":now()}
    contents[item["id"]] = item
    return item

@app.get("/api/content")
def list_content():
    return list(contents.values())[::-1]

@app.post("/api/video/render")
def render_video(content_id: str):
    if content_id not in contents: raise HTTPException(404,"Content not found")
    return {"job_id":f"render-{content_id}","status":"queued","message":"演示渲染任务已入队；接入素材和 FFmpeg 渲染配置后可执行真实渲染。"}

@app.post("/api/publishing/schedule")
def publish(payload: dict):
    cid, platform = payload.get("content_id"), payload.get("platform")
    if cid not in contents: raise HTTPException(404,"Content not found")
    if not payload.get("approved_by_human"): raise HTTPException(400,"Human approval is required")
    job = {"content_id":cid,"platform":platform,"status":"simulated","message":"模拟发布记录；尚未连接平台官方发布 API。","created_at":now()}
    publishes.insert(0,job)
    return job

@app.post("/api/leads")
def add_lead(data: LeadIn):
    d = data.model_dump()
    score = 20 + (15 if d["company"] else 0) + (25 if len(d["need"]) >= 12 else 0) + (20 if d["consent_to_contact"] else 0)
    lead = {"id":str(uuid4())[:8],**d,"score":min(score,100),"stage":"new","next_action":"确认需求并安排首次沟通" if d["consent_to_contact"] else "等待客户主动联系或补充联系授权","created_at":now()}
    leads[lead["id"]] = lead
    return lead

@app.get("/api/leads")
def list_leads():
    return list(leads.values())[::-1]

@app.post("/api/ads/analyze")
def analyze(metric: AdMetric):
    m = metric.model_dump()
    cpl = m["spend"]/m["leads"] if m["leads"] else None
    checks = []
    if m["spend"] >= m["spend_daily_limit"]: checks.append(("critical","达到日预算阈值",f'已消耗 {m["spend"]:.2f}，达到设定上限。'))
    if cpl is not None and cpl > m["cpl_target"]: checks.append(("warning","获客成本高于目标",f'当前 CPL {cpl:.2f}，目标 {m["cpl_target"]:.2f}。建议检查素材、受众和落地页。'))
    if m["spend"] > 0 and m["leads"] == 0: checks.append(("warning","有消耗但暂无线索","请检查转化链路、埋点和表单可用性。"))
    created=[]
    for level,title,detail in checks:
        a={"id":str(uuid4())[:8],"level":level,"title":title,"detail":detail,"created_at":now()}
        alerts.insert(0,a); created.append(a)
    return {"alerts":created}

@app.get("/api/alerts")
def list_alerts():
    return alerts

@app.post("/api/sales/assist")
def sales_assist(payload: dict):
    lead = leads.get(payload.get("lead_id"))
    if not lead: raise HTTPException(404,"Lead not found")
    if not lead["consent_to_contact"]:
        reply="客户尚未明确同意后续联系。建议先在当前会话中回答问题，并尊重其联系偏好。"
        action="等待客户授权后再安排主动跟进"
    else:
        reply=f'感谢你的咨询！关于「{lead["need"] or payload.get("latest_message","")}」，我们可以先了解一下目前的业务情况和希望解决的问题，再给你一份更有针对性的建议。你方便简单介绍一下现状吗？'
        action="由销售人员审核建议回复，并确认下一次跟进时间"
    return {"lead_id":lead["id"],"suggested_reply":reply,"next_action":action,"requires_human_approval":True}
