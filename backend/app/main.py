from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models, schemas
from .scanner import run_scan
from .ai import recommend

models.Base.metadata.create_all(bind=engine)
app=FastAPI(title='AccessAI API',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://127.0.0.1:5173','http://localhost:5173'],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])

@app.get('/api/health')
def health(): return {'status':'ok','service':'AccessAI','database':'connected'}

@app.post('/api/scan')
async def create_scan(payload: schemas.ScanRequest, db: Session=Depends(get_db)):
    try:
        result=await run_scan(str(payload.url),payload.max_pages)
    except ValueError as exc:
        raise HTTPException(status_code=400,detail=str(exc))
    except Exception:
        raise HTTPException(status_code=502,detail='The website could not be loaded or scanned. It may be unavailable or block automated browsers.')
    scan=models.Scan(url=str(payload.url),status='completed',score=result['score'],total_violations=len(result['issues']),pages_scanned=result['pages_scanned'])
    db.add(scan); db.flush()
    for item in result['issues']:
        db.add(models.Issue(scan_id=scan.id,**item))
    db.commit(); db.refresh(scan)
    return {'id':scan.id,'url':scan.url,'status':scan.status,'score':scan.score,'total_violations':scan.total_violations,'pages_scanned':scan.pages_scanned}

@app.get('/api/scans')
def scans(db: Session=Depends(get_db)):
    return db.query(models.Scan).order_by(models.Scan.created_at.desc()).all()

@app.get('/api/scans/{scan_id}')
def scan(scan_id:int,db:Session=Depends(get_db)):
    item=db.query(models.Scan).filter(models.Scan.id==scan_id).first()
    if not item: raise HTTPException(404,'Scan not found')
    return item

@app.get('/api/scans/{scan_id}/issues')
def issues(scan_id:int,db:Session=Depends(get_db)):
    if not db.query(models.Scan).filter(models.Scan.id==scan_id).first(): raise HTTPException(404,'Scan not found')
    return db.query(models.Issue).filter(models.Issue.scan_id==scan_id).all()

@app.post('/api/recommendations')
def recommendations(payload:dict):
    issue=payload.get('issue')
    if not isinstance(issue,dict): raise HTTPException(422,'An issue object is required')
    return recommend(issue)

@app.post('/api/verify')
async def verify(payload:dict,db:Session=Depends(get_db)):
    previous_id=payload.get('previous_scan_id')
    url=payload.get('url')
    if not previous_id or not url: raise HTTPException(422,'previous_scan_id and url are required')
    previous=db.query(models.Scan).filter(models.Scan.id==previous_id).first()
    if not previous: raise HTTPException(404,'Previous scan not found')
    try: return await create_scan(schemas.ScanRequest(url=url,max_pages=payload.get('max_pages',5)),db)
    except HTTPException: raise

@app.get('/api/reports/{scan_id}')
def report(scan_id:int,db:Session=Depends(get_db)):
    scan=db.query(models.Scan).filter(models.Scan.id==scan_id).first()
    if not scan: raise HTTPException(404,'Report not found')
    return {'scan':scan,'issues':db.query(models.Issue).filter(models.Issue.scan_id==scan_id).all(),'limitations':'Automated axe-core results indicate accessibility issues and do not guarantee WCAG conformance.'}

@app.delete('/api/scans/{scan_id}')
def delete_scan(scan_id:int,db:Session=Depends(get_db)):
    scan=db.query(models.Scan).filter(models.Scan.id==scan_id).first()
    if not scan: raise HTTPException(404,'Scan not found')
    db.delete(scan); db.commit()
    return {'deleted':True,'id':scan_id}
