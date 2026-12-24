from __future__ import annotations
from typing import Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from .database import engine, tables

app = FastAPI(title='ACL Arabic Roots API', version='1.0.0', description='Read-only API for the Arabic Comprehensive Lexicon roots database.')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:3000'], allow_credentials=True, allow_methods=['GET'], allow_headers=['*'])

@app.get('/api/health')
def health():
    try:
        with engine.connect() as conn: conn.exec_driver_sql('SELECT 1')
        return {'status':'ok','database':'connected','mode':'read-only' if engine.dialect.name == 'sqlite' else 'configured'}
    except SQLAlchemyError as exc:
        raise HTTPException(503, detail='Database unavailable') from exc

@app.get('/api/stats')
def stats():
    t=tables(); r=t['roots']; s=t['sources']; rs=t['root_sources']
    with engine.connect() as c:
        total=c.scalar(select(func.count()).select_from(r)) or 0
        statuses={x[0]:x[1] for x in c.execute(select(r.c.status,func.count()).group_by(r.c.status))}
        types={x[0]:x[1] for x in c.execute(select(r.c.root_type,func.count()).group_by(r.c.root_type))}
        return {'roots':total,'sources':c.scalar(select(func.count()).select_from(s)) or 0,'references':c.scalar(select(func.count()).select_from(rs)) or 0,'verified_references':c.scalar(select(func.count()).select_from(rs).where(rs.c.verified==1)) or 0,'statuses':statuses,'types':types}

@app.get('/api/roots')
def root_list(q:str='', letter:str='', status:str='', type:str='', source:str='', limit:int=Query(25,ge=1,le=100), offset:int=Query(0,ge=0)):
    t=tables(); r=t['roots']; rs=t['root_sources']; s=t['sources']; conditions=[]
    if q:
        like=f'%{q.strip()}%'; conditions.append(or_(r.c.canonical.like(like),r.c.normalized.like(like),r.c.radical_1.like(like),r.c.radical_2.like(like),r.c.radical_3.like(like)))
    if letter: conditions.append(r.c.radical_1==letter)
    if status: conditions.append(r.c.status==status)
    if type: conditions.append(r.c.root_type==type)
    if source: conditions.append(select(rs.c.root_id).join(s,rs.c.source_id==s.c.id).where(and_(rs.c.root_id==r.c.id,s.c.code==source)).exists())
    where=and_(*conditions) if conditions else None
    refs=select(func.count()).select_from(rs).where(rs.c.root_id==r.c.id).scalar_subquery()
    verified=select(func.count()).select_from(rs).where(and_(rs.c.root_id==r.c.id,rs.c.verified==1)).scalar_subquery()
    stmt=select(r.c.id,r.c.canonical,r.c.normalized,r.c.radical_count,r.c.root_type,r.c.status,r.c.confidence,refs.label('reference_count'),verified.label('verified_count'))
    count=select(func.count()).select_from(r)
    if where is not None: stmt=stmt.where(where); count=count.where(where)
    stmt=stmt.order_by(r.c.canonical,r.c.id).limit(limit).offset(offset)
    with engine.connect() as c:
        items=[dict(x._mapping) for x in c.execute(stmt)]
        return {'items':items,'total':c.scalar(count) or 0,'limit':limit,'offset':offset}

@app.get('/api/roots/{root_id}')
def root_detail(root_id:int):
    t=tables(); r=t['roots']; rs=t['root_sources']; s=t['sources']
    with engine.connect() as c:
        row=c.execute(select(r).where(r.c.id==root_id)).mappings().first()
        if not row: raise HTTPException(404,detail='root_not_found')
        data=dict(row)
        data['reference_count']=c.scalar(select(func.count()).select_from(rs).where(rs.c.root_id==root_id)) or 0
        data['verified_count']=c.scalar(select(func.count()).select_from(rs).where(and_(rs.c.root_id==root_id,rs.c.verified==1))) or 0
        data['references']=[dict(x._mapping) for x in c.execute(select(s.c.code,s.c.title,s.c.author,s.c.edition,s.c.publisher,s.c.url,rs.c.page_ref,rs.c.entry_ref,rs.c.evidence_type,rs.c.verified,rs.c.quotation_note).join(rs,rs.c.source_id==s.c.id).where(rs.c.root_id==root_id).order_by(s.c.title,rs.c.page_ref))]
        for key,table,cols in [('meanings',t['meanings'],['meaning','domain','sense_order','status','note']),('variants',t['root_variants'],['form','variant_type','note']),('derivatives',t['derivatives'],['lemma','part_of_speech','vocalization','grammatical_note'])]:
            data[key]=[dict(x) for x in c.execute(select(*(table.c[col] for col in cols)).where(table.c.root_id==root_id))]
        data['radicals']=[data.get(f'radical_{i}') for i in range(1,7) if data.get(f'radical_{i}')]
        return data

@app.get('/api/sources')
def sources_list():
    t=tables(); s=t['sources']; rs=t['root_sources']
    stmt=select(s.c.id,s.c.code,s.c.title,s.c.author,s.c.edition,s.c.publisher,s.c.publication_year,s.c.source_type,s.c.url,s.c.license,func.count(rs.c.root_id).label('reference_count'),func.count(func.distinct(rs.c.root_id)).label('root_count')).select_from(s.outerjoin(rs,rs.c.source_id==s.c.id)).group_by(s.c.id).order_by(s.c.title)
    with engine.connect() as c: return {'items':[dict(x._mapping) for x in c.execute(stmt)]}
