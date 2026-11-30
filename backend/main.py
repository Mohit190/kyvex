from datetime import datetime, timezone
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app=FastAPI(title="Kyvex AI Operations Pro API",version="0.2.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
staff=[
 {"id":"KX-104","name":"Aarav Sharma","role":"Field Coordinator","area":"North Zone","status":"Active","last_seen":"Just now","checkins":18,"initials":"AS"},
 {"id":"KX-105","name":"Simran Kaur","role":"Field Associate","area":"Central Zone","status":"Active","last_seen":"8 min ago","checkins":14,"initials":"SK"},
 {"id":"KX-106","name":"Kabir Singh","role":"Volunteer Lead","area":"East Zone","status":"On task","last_seen":"15 min ago","checkins":11,"initials":"KS"},
 {"id":"KX-107","name":"Meera Das","role":"Field Associate","area":"West Zone","status":"Offline","last_seen":"1 hr ago","checkins":9,"initials":"MD"},
 {"id":"KX-108","name":"Rohan Verma","role":"Area Supervisor","area":"South Zone","status":"Active","last_seen":"4 min ago","checkins":21,"initials":"RV"},
]
reports=[
 {"id":"ISS-801","title":"Streetlight outage reported","area":"North Zone","category":"Infrastructure","priority":"High","status":"Open","created_at":"Today, 09:42","description":"Non-functional streetlight near the community park."},
 {"id":"ISS-802","title":"Community hall access request","area":"Central Zone","category":"Facilities","priority":"Medium","status":"In review","created_at":"Today, 09:15","description":"Coordinate access for a scheduled public meeting."},
 {"id":"ISS-803","title":"Water supply disruption","area":"East Zone","category":"Public utility","priority":"High","status":"Assigned","created_at":"Yesterday, 17:20","description":"Intermittent water supply; forwarded to civic contact."},
 {"id":"ISS-804","title":"Road maintenance request","area":"West Zone","category":"Infrastructure","priority":"Low","status":"Resolved","created_at":"Yesterday, 15:05","description":"Pothole reported near the market road."},
]
events=[
 {"id":"EV-201","name":"Volunteer coordination meeting","area":"Central Zone","date":"2026-11-20","time":"10:30","attendees":24,"status":"Scheduled"},
 {"id":"EV-202","name":"Public service help desk","area":"North Zone","date":"2026-11-21","time":"12:00","attendees":12,"status":"Planning"},
 {"id":"EV-203","name":"Field team briefing","area":"East Zone","date":"2026-11-22","time":"09:00","attendees":18,"status":"Scheduled"},
]
tasks=[
 {"id":"TSK-01","title":"Review new infrastructure report","agent":"Issue Triage Agent","status":"Completed","time":"09:43"},
 {"id":"TSK-02","title":"Prepare daily field activity summary","agent":"Reporting Agent","status":"Running","time":"09:45"},
 {"id":"TSK-03","title":"Check duplicate issue submissions","agent":"Data Quality Agent","status":"Queued","time":"09:47"},
]
checkins=[]
class ReportIn(BaseModel):
 title:str=Field(min_length=3,max_length=120)
 area:str
 category:str
 priority:str="Medium"
 description:str=""
class CheckInIn(BaseModel):
 staff_id:str
 area:str
 note:str=""
class StatusIn(BaseModel):
 status:str
@app.get("/")
def home(): return {"service":"Kyvex AI Operations Pro","status":"online"}
@app.get("/api/overview")
def overview():
 return {"active_staff":sum(x["status"]!="Offline" for x in staff),"open_reports":sum(x["status"] in ["Open","Assigned"] for x in reports),"events":len(events),"checkins_today":52+len(checkins),"staff":staff,"reports":reports,"events_list":events,"tasks":tasks,
 "recent_activity":[{"time":"09:42","text":"New infrastructure report submitted","type":"report"},{"time":"09:28","text":"Aarav Sharma checked in — North Zone","type":"checkin"},{"time":"09:15","text":"Community hall request moved to review","type":"update"},{"time":"08:50","text":"Volunteer coordination meeting created","type":"event"}],
 "weekly":[{"day":"Mon","reports":12,"checkins":31},{"day":"Tue","reports":18,"checkins":39},{"day":"Wed","reports":14,"checkins":36},{"day":"Thu","reports":22,"checkins":52},{"day":"Fri","reports":17,"checkins":44},{"day":"Sat","reports":9,"checkins":28},{"day":"Sun","reports":6,"checkins":19}],
 "zones":[{"name":"North Zone","activity":86,"staff":8},{"name":"Central Zone","activity":72,"staff":6},{"name":"East Zone","activity":64,"staff":5},{"name":"West Zone","activity":48,"staff":4},{"name":"South Zone","activity":38,"staff":3}]}
@app.get("/api/staff")
def get_staff(): return staff
@app.post("/api/checkins")
def checkin(p:CheckInIn):
 s=next((x for x in staff if x["id"]==p.staff_id),None)
 if not s: raise HTTPException(404,"Staff not found")
 row={"id":str(uuid4())[:8].upper(),"staff_id":p.staff_id,"name":s["name"],"area":p.area,"note":p.note,"timestamp":datetime.now(timezone.utc).isoformat()}
 checkins.insert(0,row);s["last_seen"]="Just now";s["status"]="Active";s["checkins"]+=1
 return row
@app.get("/api/reports")
def get_reports(): return reports
@app.post("/api/reports")
def add_report(p:ReportIn):
 r={"id":f"ISS-{800+len(reports)+1}","title":p.title,"area":p.area,"category":p.category,"priority":p.priority,"status":"Open","created_at":datetime.now().strftime("%b %d, %H:%M"),"description":p.description}
 reports.insert(0,r);return r
@app.patch("/api/reports/{rid}")
def update_report(rid:str,p:StatusIn):
 r=next((x for x in reports if x["id"]==rid),None)
 if not r: raise HTTPException(404,"Report not found")
 if p.status not in ["Open","In review","Assigned","Resolved"]: raise HTTPException(400,"Invalid status")
 r["status"]=p.status;return r
@app.get("/api/events")
def get_events(): return events
@app.get("/api/agents")
def get_agents(): return {"agents":[{"name":"Issue Triage Agent","state":"Operational","runs":128,"success":"98.4%"},{"name":"Reporting Agent","state":"Running","runs":76,"success":"99.1%"},{"name":"Data Quality Agent","state":"Queued","runs":54,"success":"97.8%"},{"name":"Field Coordination Agent","state":"Operational","runs":203,"success":"99.6%"}],"tasks":tasks}
