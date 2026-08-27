import urllib.request
url='http://127.0.0.1:8000/static/images/library_pic.webp'
try:
    r=urllib.request.urlopen(url, timeout=5)
    print('OK', r.status, r.getheader('Content-Type'))
except Exception as e:
    print('ERR', type(e).__name__, e)
