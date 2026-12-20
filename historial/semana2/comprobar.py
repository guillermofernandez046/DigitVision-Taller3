import json
import sys
import time
from pathlib import Path

import httpx


def check(port):
    url = f'http://127.0.0.1:{port}'
    with httpx.Client(base_url=url, trust_env=False) as client:
        for step in range(60):
            try:
                health = client.get('/health').raise_for_status().json()
                break
            except httpx.ConnectError:
                if step == 59:
                    raise
                time.sleep(.25)
        sample = json.loads(Path('../exports/input_example.json').read_text())
        result = client.post('/predict', json=sample).raise_for_status().json()
        invalid = client.post('/predict', json={'pixels': []}).status_code
        version = json.loads(Path('release/manifest.json').read_text())['model_version']
        if (health != dict(status='ok', model_version=version) or invalid != 422
                or result != dict(predicted_digit=7, model_version=version)):
            raise ValueError((health, result, invalid))
        return dict(url=url, health=health, predict=result, invalid=invalid)


if __name__ == '__main__':
    print(json.dumps(check(int(sys.argv[1])), indent=2))
