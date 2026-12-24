from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_is_read_only():
    response=client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_stats_match_seed_database():
    data=client.get('/api/stats').json()
    assert data['roots'] == 7051
    assert data['sources'] == 10
    assert data['references'] == 17661
    assert data['verified_references'] == 0

def test_search_and_detail():
    response=client.get('/api/roots',params={'q':'أبب','limit':1})
    assert response.status_code == 200
    assert response.json()['total'] >= 1
    root=response.json()['items'][0]
    detail=client.get(f"/api/roots/{root['id']}")
    assert detail.status_code == 200
    assert detail.json()['canonical'] == 'أبب'
    assert len(detail.json()['references']) >= 1

def test_filters_are_bounded():
    response=client.get('/api/roots',params={'limit':500})
    assert response.status_code == 422
