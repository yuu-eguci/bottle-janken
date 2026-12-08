#!/usr/bin/env python3

import os
import random
from pathlib import Path

from bottle import Bottle, request, response, run, static_file, template

BASE_DIR = Path(__file__).resolve().parent
# Bottle はこのリストの id でテンプレートをキャッシュするので、使い回します。
TEMPLATE_LOOKUP = [BASE_DIR / 'views']

# judge() の引数と戻り値の順です。
HANDS = ('rock', 'scissors', 'paper')
RESULT_NAMES = ('draw', 'lost', 'won')
# 回数の欄からはみ出さない上限です。
MAX_COUNT = 99999

app = Bottle()


@app.hook('after_request')
def add_security_headers():
    response.set_header('X-Content-Type-Options', 'nosniff')
    response.set_header('X-Frame-Options', 'DENY')
    response.set_header('Referrer-Policy', 'no-referrer')


def judge(his, mine):
    """あなたの手 his とコンピュータの手 mine から勝敗を返します。

    手は 0: グー, 1: チョキ, 2: パー です。
    勝敗は 0: あいこ, 1: 負け, 2: 勝ち です。
    """
    return (his - mine) % 3


@app.error(404)
def error_404(err):
    """存在しないページはトップへ戻します。存在しない画像などはそのまま 404 です。"""
    if request.path.startswith('/static/'):
        return 'Not Found'
    response.status = 302
    response.set_header('Location', '/')
    return ''


@app.route('/static/<file_path>')
def static(file_path):
    return static_file(file_path, root=BASE_DIR / 'static')


def form_int(name, valid):
    """POST された name の値を int で返します。 valid を満たさないときは None です。"""
    try:
        value = int(request.forms.get(name))
    except TypeError, ValueError:
        return None
    return value if valid(value) else None


@app.route('/', method=['GET', 'POST'])
def janken():
    counter = {
        name: form_int(name, lambda v: 0 <= v <= MAX_COUNT) or 0
        for name in RESULT_NAMES
    }
    hand = {'mine': -1, 'his': -1}
    result = -1

    his = form_int('his', lambda v: 0 <= v <= 2)
    if his is not None:
        hand = {'mine': random.randint(0, 2), 'his': his}
        result = judge(his, hand['mine'])
        name = RESULT_NAMES[result]
        counter[name] = min(counter[name] + 1, MAX_COUNT)

    return template(
        'janken',
        template_lookup=TEMPLATE_LOOKUP,
        hands=HANDS,
        results=RESULT_NAMES,
        counter=counter,
        hand=hand,
        result=result,
    )


if __name__ == '__main__':
    run(app, host=os.environ.get('JANKEN_HOST', '127.0.0.1'), port=8000)
