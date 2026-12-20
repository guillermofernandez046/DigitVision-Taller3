import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from app.main import app

sample = json.loads(Path('release/input_example.json').read_text())


@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c:
        yield c


def test_example(client):
    health = client.get('/health')
    assert health.status_code == 200 and health.json()['status'] == 'ok'
    response = client.post('/predict', json=sample)
    assert response.status_code == 200
    assert response.json() == {'predicted_digit': 7, 'model_version': health.json()['model_version']}


@pytest.mark.parametrize('body', [{}, {**sample,'extra':1}, *[
    {'pixels': p} for p in [[0]*63,[0]*65,[[0]*8]*8]+[[x]+[0]*63 for x in (-1,17,True,1.5,'1')]
]])
def test_invalid(client, body):
    assert client.post('/predict', json=body).status_code == 422


def test_dashboard(client):
    page = client.get('/')
    assert page.status_code == 200
    assert 'Laboratorio de escritura' in page.text
    for asset in ('style.css', 'dashboard.js'):
        assert '/assets/' + asset in page.text
        assert client.get('/assets/' + asset).status_code == 200
    data = client.get('/assets/examples.json').json()
    assert data['original'] == sample['pixels']
    assert len(data['digits']) == 10
    for variants in data['digits']:
        assert len(variants) == 3
        for pixels in variants:
            assert len(pixels) == 64
            assert all(type(x) is int and 0 <= x <= 16 for x in pixels)
