from unittest.mock import Mock
import httpx
from scripts.check import wait_ready, version

def test_retry_disconnect():
    client = Mock()
    ready = httpx.Response(200, json={'status':'ok','model_version':version})
    client.get.side_effect = [httpx.RemoteProtocolError('Server disconnected'), ready]
    assert wait_ready(client) is ready
    assert client.get.call_count == 2
