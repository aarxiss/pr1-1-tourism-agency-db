from __future__ import annotations
import html
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'tourism.db'
SCHEMA = ROOT / 'schema_and_seed.sql'

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con

def esc(x):
    return html.escape('' if x is None else str(x))

def table(headers, rows):
    th = ''.join(f'<th>{esc(x)}</th>' for x in headers)
    trs = ''.join('<tr>'+''.join(f'<td>{esc(x)}</td>' for x in row)+'</tr>' for row in rows)
    if not rows: trs=f'<tr><td colspan="{len(headers)}">Записів немає</td></tr>'
    return f'<div class="wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def page(title, body):
    links=[('/', 'Огляд'),('/schema','Структура БД'),('/tours','Каталог турів'),('/bookings','Бронювання'),('/checks','Обмеження')]
    nav=''.join(f'<a href="{u}">{n}</a>' for u,n in links)
    return f'''<!doctype html><html lang="uk"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f6f8;color:#17212b;font:16px/1.45 "Segoe UI",Arial,sans-serif}}header{{background:#fff;border-bottom:1px solid #d8dfe6;padding:16px max(calc((100vw - 1160px)/2),24px)}}header h1{{font-size:24px;margin:0 0 10px}}nav{{display:flex;gap:8px;flex-wrap:wrap}}nav a{{background:#24556b;color:#fff;border-radius:4px;padding:7px 12px;text-decoration:none;font-size:14px}}main{{max-width:1160px;margin:22px auto;padding:0 22px}}.card{{background:white;border:1px solid #d8dfe6;border-radius:7px;padding:18px 20px;margin-bottom:16px}}h2{{font-size:21px;margin:0 0 8px}}h3{{font-size:17px;margin:15px 0 6px}}p{{margin:6px 0 12px}}.muted{{color:#4b5964;font-size:14px}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.entity{{border:1px solid #cdd6dd;padding:10px;border-radius:5px;background:#fbfcfd}}.entity b{{display:block;margin-bottom:3px}}.wrap{{overflow:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border:1px solid #d8dfe6;padding:8px 10px;text-align:left;vertical-align:top}}th{{background:#e9eef2}}pre{{white-space:pre-wrap;background:#f4f6f8;border:1px solid #d8dfe6;border-radius:4px;padding:10px;font:12px/1.4 Consolas,monospace}}.ok{{color:#165d37;font-weight:600}}.bad{{color:#8b2525;font-weight:600}}@media(max-width:820px){{.grid{{grid-template-columns:1fr 1fr}}}}@media(max-width:600px){{.grid{{grid-template-columns:1fr}}}}
</style><header><h1>ПР №1.1 · Туристична агенція</h1><nav>{nav}</nav></header><main>{body}</main></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route=urlparse(self.path).path
        with connect() as db:
            if route=='/':
                names=['countries','hotels','tours','clients','bookings','payments']
                rows=[(n,db.execute(f'SELECT COUNT(*) FROM {n}').fetchone()[0]) for n in names]
                body='<section class="card"><h2>Модель даних</h2><p>База зберігає напрямки, готелі, тури, клієнтів, бронювання та платежі.</p>'+table(['Таблиця','Записів'],rows)+'</section>'
                body+='<section class="card"><h2>Зв’язки</h2><p>Країна 1:N Готель · Готель 1:N Тур · Клієнт 1:N Бронювання · Тур 1:N Бронювання · Бронювання 1:N Платіж.</p><p class="muted">Зв’язки реалізовані зовнішніми ключами SQLite.</p></section>'
            elif route=='/schema':
                data=[('Країни','countries','PK country_id · UNIQUE country_name · currency_code'),('Готелі','hotels','PK hotel_id · FK country_id · CHECK stars 1–5'),('Тури','tours','PK tour_id · FK hotel_id · CHECK price/date/seats'),('Клієнти','clients','PK client_id · UNIQUE email, phone'),('Бронювання','bookings','PK booking_id · FK client_id, tour_id · CHECK people/status'),('Платежі','payments','PK payment_id · FK booking_id · CHECK amount/method/status')]
                cards=''.join(f'<div class="entity"><b>{ru} ({en})</b>{esc(desc)}</div>' for ru,en,desc in data)
                body=("<section class='card'><h2>Сутності та обмеження</h2>"
                      "<p>Метадані таблиць отримуються з SQLite. Для зв’язків установлені "
                      "ON UPDATE CASCADE та ON DELETE RESTRICT.</p><div class='grid'>"+cards+
                      "</div><h3>Перевірка метаданих</h3>"
                      "<p class='muted'>PRAGMA table_info bookings · PRAGMA foreign_key_list bookings</p></section>")
            elif route=='/tours':
                sql="SELECT t.tour_name, c.country_name, h.city, h.hotel_name, t.start_date, t.duration_days, t.price_per_person, t.seats_total FROM tours t JOIN hotels h ON h.hotel_id=t.hotel_id JOIN countries c ON c.country_id=h.country_id ORDER BY t.start_date"
                rows=[tuple(r) for r in db.execute(sql)]
                body='<section class="card"><h2>Каталог турів</h2><p>Результат JOIN для трьох пов’язаних таблиць.</p><pre>'+esc(sql)+'</pre>'+table(['Тур','Країна','Місто','Готель','Початок','Днів','Ціна, грн','Місць'],rows)+'</section>'
            elif route=='/bookings':
                sql="SELECT b.booking_id, cl.full_name, t.tour_name, b.people_count, b.booking_status, COALESCE(SUM(CASE WHEN p.payment_status='успішна' THEN p.amount ELSE 0 END),0) paid_amount FROM bookings b JOIN clients cl ON cl.client_id=b.client_id JOIN tours t ON t.tour_id=b.tour_id LEFT JOIN payments p ON p.booking_id=b.booking_id GROUP BY b.booking_id ORDER BY b.booking_id"
                rows=[tuple(r) for r in db.execute(sql)]
                body='<section class="card"><h2>Бронювання та оплати</h2><p>У підсумок включено лише платежі зі статусом «успішна».</p><pre>'+esc(sql)+'</pre>'+table(['№','Клієнт','Тур','Осіб','Статус','Сплачено, грн'],rows)+'</section>'
            elif route=='/checks':
                try:
                    db.execute('SAVEPOINT fk_test')
                    db.execute("INSERT INTO tours(hotel_id,tour_name,start_date,end_date,duration_days,price_per_person,seats_total) VALUES(999,'Тест','2027-01-01','2027-01-02',1,1,1)")
                    outcome='<p class="bad">Помилку не відхилено.</p>'
                except sqlite3.IntegrityError as e:
                    outcome=f'<p class="ok">Некоректний зовнішній ключ відхилено: {esc(e)}.</p>'
                finally:
                    try: db.execute('ROLLBACK TO fk_test'); db.execute('RELEASE fk_test')
                    except sqlite3.Error: pass
                bad=db.execute('PRAGMA foreign_key_check').fetchall()
                body='<section class="card"><h2>Перевірка обмежень цілісності</h2><p>Тестова вставка туру посилається на відсутній готель; тестові дані після перевірки не зберігаються.</p>'+outcome+f'<p>Порушень у збереженій БД: <b>{len(bad)}</b>.</p></section>'
            else:
                self.send_error(404);return
        payload=page('ПР №1.1 · '+route,body).encode('utf-8')
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload)
    def log_message(self,fmt,*args): print(fmt%args)

if __name__=='__main__':
    if not DB.exists():
        with sqlite3.connect(DB) as con:
            con.execute('PRAGMA foreign_keys=ON');con.executescript(SCHEMA.read_text(encoding='utf-8-sig'))
    print('Сервер: http://127.0.0.1:8766')
    ThreadingHTTPServer(('127.0.0.1',8766),Handler).serve_forever()
