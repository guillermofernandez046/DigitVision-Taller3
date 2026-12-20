import json, time, sys, statistics, math, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import httpx

sample=json.loads(Path('release/input_example.json').read_text())
version=json.loads(Path('release/manifest.json').read_text())['model_version']
expected={'model_version':version,'predicted_digit':7}

def wait_ready(client):
    deadline = time.monotonic() + 60
    while True:
        try:
            response = client.get('/health', timeout=3)
            if response.status_code == 200:
                assert response.json() == {'status':'ok','model_version':version}
                return response
            if response.status_code < 500:
                response.raise_for_status()
            reason = f'HTTP {response.status_code}'
        except httpx.TransportError as exc:
            reason = f'{type(exc).__name__}: {exc}'
        if time.monotonic() >= deadline:
            raise RuntimeError(f'/health no disponible tras 60 s. Último fallo: {reason}')
        time.sleep(.5)

def check(url,mode):
    if mode=='asgi':
        from fastapi.testclient import TestClient
        from app.main import app
        transport=TestClient(app)
    else:
        transport=httpx.Client(base_url=url,trust_env=False,timeout=15)
    with transport as client:
        result={'mode':mode,'url':url,'python_client':sys.version.split()[0]}
        if mode=='cloud':
            denied=client.get('/health').status_code
            assert denied in (401,403)
            result['unauthorized']=denied
            client.headers['Authorization']='Bearer '+os.environ['ID_TOKEN']
        h=wait_ready(client)
        p=client.post('/predict',json=sample)
        bad=client.post('/predict',json={})
        assert p.status_code==200 and p.json()==expected and bad.status_code==422
        result.update(health=h.json(),prediction=p.json(),invalid=bad.status_code,benchmark=[])
        def request(_):
            start=time.perf_counter()
            try:
                r=client.post('/predict',json=sample)
                ok=r.status_code==200 and r.json()==expected
            except (httpx.HTTPError,ValueError):
                ok=False
            return (time.perf_counter()-start)*1000,ok
        for n,w in [(12,1),(12,4),(30,5),(50,10)]:
            start=time.perf_counter()
            with ThreadPoolExecutor(w) as pool:
                rows=list(pool.map(request,range(n)))
            elapsed=time.perf_counter()-start
            ms=sorted(t for t,_ in rows)
            result['benchmark'].append(dict(n=n,workers=w,errors=sum(not ok for _,ok in rows),
                mean_ms=round(statistics.mean(ms),2),min_ms=round(ms[0],2),max_ms=round(ms[-1],2),
                p95_ms=round(ms[math.ceil(.95*n)-1],2),req_s=round(n/elapsed,2)))
        Path('evidencias').mkdir(exist_ok=True)
        data=json.dumps(result,indent=2)
        Path(f'evidencias/{mode}.json').write_text(data)
        print(data)
        assert not any(row['errors'] for row in result['benchmark'])

if __name__=='__main__':
    if sys.argv[1:]==['asgi']:
        check('in-process','asgi')
    elif len(sys.argv)>1:
        check(sys.argv[2],sys.argv[1])
    else:
        import socket
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            port=str(s.getsockname()[1])
            s.set_inheritable(True)
            proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--fd',str(s.fileno()),'--log-level','error','--no-access-log'],pass_fds=(s.fileno(),))
        try:
            check('http://127.0.0.1:'+port,'local')
        finally:
            proc.terminate()
            proc.wait()
