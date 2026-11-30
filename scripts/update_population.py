#!/usr/bin/env python3
"""宇都宮市CKAN公開データから最新の住民基本台帳人口を取得する。失敗時は既存データを維持。"""
import csv
import io
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'population.json'
RESOURCE = '6f1bbb25-1c21-461d-a24c-dc34249bfa68'
BASE = 'https://catalog.city.utsunomiya.tochigi.jp'
CSV_URL = BASE+'/dataset/4203a0e9-f32d-4376-b733-b674f26a1849/resource/'+RESOURCE+'/download/092011_population_brr_total.csv'


def load(url):
    req = urllib.request.Request(url, headers={'User-Agent':'UtsunomiyaPublicTransportData/1.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def rows_from_api():
    url = BASE+'/api/3/action/datastore_search?resource_id='+RESOURCE+'&limit=10000'
    obj = json.loads(load(url).decode('utf-8-sig'))
    if not obj.get('success'):
        raise ValueError('CKAN API unsuccessful')
    return obj['result']['records']


def rows_from_csv():
    b = load(CSV_URL)
    for enc in ['utf-8-sig','cp932','shift_jis']:
        try:
            return list(csv.DictReader(io.StringIO(b.decode(enc))))
        except UnicodeDecodeError:
            continue
    raise ValueError('CSV encoding could not be decoded')


def extract(rows):
    candidates=[]
    for r in rows:
        normalized={re.sub(r'[\s\[\]［］]','',str(k)):v for k,v in r.items()}
        def find(keys):
            for key,value in normalized.items():
                if any(q in key for q in keys): return value
            return None
        try:
            y=int(str(find(['年'])).replace(',','').strip())
            m=int(str(find(['月'])).replace(',','').strip())
            p=int(str(find(['総人口'])).replace(',','').strip())
            if 2000<=y<=2100 and 1<=m<=12 and 400000<p<600000:
                candidates.append((y,m,p))
        except (TypeError,ValueError): pass
    if not candidates: raise ValueError('No valid population rows found; existing data unchanged')
    y,m,p=max(candidates,key=lambda x:(x[0],x[1]))
    # データの「年」「月」は各月末現在として扱う（市のデータセット説明による）
    import calendar
    date_str=f'{y:04d}-{m:02d}-{calendar.monthrange(y,m)[1]:02d}'
    return {'population':p,'as_of':date_str,'population_kind':'住民基本台帳人口（各月末現在）','updated':True}


def main():
    errors=[]
    for source in (rows_from_api,rows_from_csv):
        try:
            latest=extract(source())
            old=json.loads(TARGET.read_text(encoding='utf-8'))
            # 過去のデータに逆戻りしない
            if old.get('updated') and old.get('as_of','')>latest['as_of']:
                print('Existing population is newer; no change')
                return
            if old!=latest:
                TARGET.write_text(json.dumps(latest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
                print('Updated',latest)
            else: print('Already up-to-date',latest)
            return
        except Exception as exc:
            errors.append(str(exc))
    raise RuntimeError('Population refresh failed; keeping previous values: '+ ' / '.join(errors))

if __name__=='__main__': main()
