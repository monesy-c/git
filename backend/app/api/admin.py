"""
访问统计接口

- GET /api/admin/stats      访问数据（JSON）
- GET /api/admin/dashboard  监控面板（网页，每 3 秒自动刷新）

说明：统计基于进程内存，服务重启后从零开始计数；注册人数来自数据库。
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.stats import tracker
from app.models.models import User

router = APIRouter(prefix="/api/admin", tags=["管理统计"])


@router.get("/stats", summary="访问统计")
def stats(db: Session = Depends(get_db)):
    """返回注册人数、在线人数和最近的访问记录"""
    now = datetime.now()
    today_start = datetime(now.year, now.month, now.day)
    week_start = today_start - timedelta(days=7)

    total_users = db.query(func.count(User.id)).scalar() or 0
    today_new = db.query(func.count(User.id)).filter(User.created_at >= today_start).scalar() or 0
    week_new = db.query(func.count(User.id)).filter(User.created_at >= week_start).scalar() or 0

    active_5 = tracker.active_users(300)
    active_30 = tracker.active_users(1800)

    ids = {item["user_id"] for item in active_30}
    info = {}
    if ids:
        for user in db.query(User).filter(User.id.in_(ids)).all():
            info[user.id] = {
                "nickname": user.nickname,
                "school": user.school,
                "major": user.major,
                "grade": user.grade,
            }

    online = []
    for item in sorted(active_30, key=lambda x: x["last_seen_seconds"]):
        online.append({**item, **info.get(item["user_id"], {})})

    recent = []
    for item in tracker.recent_requests(30):
        recent.append({
            "time": datetime.fromtimestamp(item["time"]).strftime("%H:%M:%S"),
            "user_id": item["user_id"],
            "nickname": info.get(item["user_id"], {}).get("nickname"),
            "method": item["method"],
            "path": item["path"],
            "status": item["status"],
            "ip": item["ip"],
        })

    return {
        "total_users": total_users,
        "today_new_users": today_new,
        "week_new_users": week_new,
        "active_5min": len(active_5),
        "active_30min": len(active_30),
        "online": online,
        "recent_requests": recent,
        "total_requests": tracker.total_requests(),
        "uptime_seconds": tracker.uptime_seconds(),
        "server_time": now.strftime("%Y-%m-%d %H:%M:%S"),
    }


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>学途智导 · 访问监控</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 24px; background: #f5f7fb; color: #1f2937;
         font-family: "Microsoft YaHei", "PingFang SC", system-ui, sans-serif; }
  h1 { font-size: 20px; margin: 0 0 6px; }
  .sub { color: #6b7280; font-size: 13px; margin-bottom: 20px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
           gap: 12px; margin-bottom: 18px; }
  .card { background: #fff; border-radius: 10px; padding: 16px;
          box-shadow: 0 1px 3px rgba(0,0,0,.08); }
  .card .label { font-size: 13px; color: #6b7280; }
  .card .value { font-size: 28px; font-weight: 600; margin-top: 6px; color: #2563eb; }
  .panel { background: #fff; border-radius: 10px; padding: 16px;
           box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-bottom: 16px; }
  .panel h2 { font-size: 15px; margin: 0 0 12px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 8px 6px; border-bottom: 1px solid #eef1f6; }
  th { color: #6b7280; font-weight: 500; }
  .empty { color: #9ca3af; font-size: 13px; padding: 10px 0; }
  .ok { color: #16a34a; }
  .warn { color: #dc2626; }
</style>
</head>
<body>
<h1>学途智导 · 访问监控</h1>
<div class="sub" id="sub">加载中…</div>

<div class="cards">
  <div class="card"><div class="label">注册用户总数</div><div class="value" id="total">-</div></div>
  <div class="card"><div class="label">今日新增注册</div><div class="value" id="today">-</div></div>
  <div class="card"><div class="label">当前在线（5 分钟内）</div><div class="value" id="active5">-</div></div>
  <div class="card"><div class="label">30 分钟内活跃</div><div class="value" id="active30">-</div></div>
  <div class="card"><div class="label">本进程处理请求</div><div class="value" id="reqs">-</div></div>
</div>

<div class="panel">
  <h2>谁在用（近 30 分钟）</h2>
  <div id="online"></div>
</div>

<div class="panel">
  <h2>最近的访问</h2>
  <div id="recent"></div>
</div>

<script>
function esc(v) {
  return String(v === null || v === undefined ? "-" : v)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function table(headers, rows, emptyText) {
  if (!rows.length) return '<div class="empty">' + emptyText + '</div>';
  let html = "<table><thead><tr>";
  headers.forEach(function (h) { html += "<th>" + h + "</th>"; });
  html += "</tr></thead><tbody>";
  rows.forEach(function (cells) {
    html += "<tr>";
    cells.forEach(function (c) { html += "<td>" + c + "</td>"; });
    html += "</tr>";
  });
  return html + "</tbody></table>";
}

function ago(sec) {
  if (sec < 60) return sec + " 秒前";
  if (sec < 3600) return Math.floor(sec / 60) + " 分钟前";
  return Math.floor(sec / 3600) + " 小时前";
}

async function refresh() {
  try {
    const res = await fetch("/api/admin/stats");
    const d = await res.json();

    document.getElementById("total").textContent = d.total_users;
    document.getElementById("today").textContent = d.today_new_users;
    document.getElementById("active5").textContent = d.active_5min;
    document.getElementById("active30").textContent = d.active_30min;
    document.getElementById("reqs").textContent = d.total_requests;
    document.getElementById("sub").textContent =
      "服务器时间 " + d.server_time + " · 已运行 " + Math.floor(d.uptime_seconds / 60) +
      " 分钟 · 每 3 秒自动刷新";

    document.getElementById("online").innerHTML = table(
      ["用户 ID", "昵称", "学校", "专业", "年级", "最后活跃", "最后访问", "IP"],
      d.online.map(function (u) {
        return [esc(u.user_id), esc(u.nickname), esc(u.school), esc(u.major),
                esc(u.grade), ago(u.last_seen_seconds), esc(u.path), esc(u.ip)];
      }),
      "现在没有已登录用户在活动"
    );

    document.getElementById("recent").innerHTML = table(
      ["时间", "用户", "方法", "接口", "状态", "IP"],
      d.recent_requests.map(function (r) {
        const who = r.nickname ? esc(r.nickname) : (r.user_id ? "#" + r.user_id : "游客");
        const status = r.status < 400
          ? '<span class="ok">' + r.status + '</span>'
          : '<span class="warn">' + r.status + '</span>';
        return [esc(r.time), who, esc(r.method), esc(r.path), status, esc(r.ip)];
      }),
      "还没有访问记录"
    );
  } catch (e) {
    document.getElementById("sub").textContent = "无法连接后端：" + e;
  }
}

refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>
"""


@router.get("/dashboard", response_class=HTMLResponse, summary="访问监控面板")
def dashboard():
    """网页版访问监控面板"""
    return DASHBOARD_HTML
