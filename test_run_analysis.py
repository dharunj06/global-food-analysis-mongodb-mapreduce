import json
import sys
from urllib import request, error

url = 'http://127.0.0.1:5000/run_analysis'
req = request.Request(url, data=json.dumps({'type': 'countries'}).encode('utf-8'), headers={'Content-Type': 'application/json'})
try:
    with request.urlopen(req, timeout=10) as resp:
        body = resp.read().decode('utf-8')
        print('Status:', resp.status)
        try:
            print('JSON response:')
            print(json.dumps(json.loads(body), indent=2, ensure_ascii=False))
        except Exception:
            print('Raw response:')
            print(body)
except error.HTTPError as e:
    print('HTTPError:', e.code, e.reason)
    print(e.read().decode())
    sys.exit(1)
except Exception as e:
    print('Error:', e)
    sys.exit(2)
