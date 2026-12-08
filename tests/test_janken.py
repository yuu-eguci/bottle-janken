import subprocess
import sys
from pathlib import Path

import bottle
import pytest
from webtest import TestApp

import janken

ROCK, SCISSORS, PAPER = 0, 1, 2
DRAW, LOST, WON = 0, 1, 2
ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def client():
    return TestApp(janken.app)


@pytest.fixture
def cpu_hand(monkeypatch):
    """コンピュータの手を固定します。"""

    def fix(hand):
        monkeypatch.setattr(janken.random, 'randint', lambda a, b: hand)

    return fix


def counts(res):
    return {
        name: res.html.find('input', attrs={'name': name})['value']
        for name in ('won', 'draw', 'lost')
    }


def test_import_does_not_start_server():
    subprocess.run(
        [sys.executable, '-c', 'import janken'],
        cwd=ROOT,
        timeout=10,
        check=True,
    )


@pytest.mark.parametrize(
    ('his', 'mine', 'expected'),
    [
        (ROCK, ROCK, DRAW),
        (ROCK, SCISSORS, WON),
        (ROCK, PAPER, LOST),
        (SCISSORS, ROCK, LOST),
        (SCISSORS, SCISSORS, DRAW),
        (SCISSORS, PAPER, WON),
        (PAPER, ROCK, WON),
        (PAPER, SCISSORS, LOST),
        (PAPER, PAPER, DRAW),
    ],
)
def test_judge(his, mine, expected):
    assert janken.judge(his, mine) == expected


def test_top_page_starts_with_zero_counts(client):
    res = client.get('/')

    assert res.status_int == 200
    assert counts(res) == {'won': '0', 'draw': '0', 'lost': '0'}


def test_play_counts_up_result(client, cpu_hand):
    cpu_hand(SCISSORS)

    res = client.post('/', {'his': ROCK, 'won': 2, 'draw': 1, 'lost': 3})

    assert 'YOU WON!!' in res.text
    assert counts(res) == {'won': '3', 'draw': '1', 'lost': '3'}


def test_static_file_is_served(client):
    res = client.get('/static/00_rock.png')

    assert res.status_int == 200
    assert res.content_type == 'image/png'


def test_missing_static_file_is_404(client):
    res = client.get('/static/nope.png', status=404)

    assert 'Location' not in res.headers


def test_static_cannot_escape_static_dir(client):
    client.get('/static/..', status=403)


def test_template_is_compiled_once(client):
    client.get('/')
    cached = len(bottle.TEMPLATES)

    for _ in range(3):
        client.post('/', {'his': ROCK})

    assert len(bottle.TEMPLATES) == cached


def test_unknown_page_redirects_to_top(client):
    res = client.get('/nope')

    assert res.status_int == 302
    assert res.location.endswith('/')


def test_query_string_is_ignored(client):
    res = client.get('/?his=1&won=5')

    assert res.status_int == 200
    assert counts(res) == {'won': '0', 'draw': '0', 'lost': '0'}


@pytest.mark.parametrize('his', ['abc', '1.0', '3', '-1', '-2', ''])
def test_invalid_hand_plays_nothing(client, his):
    res = client.post('/', {'his': his, 'won': 1, 'draw': 2, 'lost': 3})

    assert res.status_int == 200
    assert counts(res) == {'won': '1', 'draw': '2', 'lost': '3'}
    for word in ('YOU WON!!', 'YOU LOST..', 'DRAW'):
        assert word not in res.text
    assert not res.html.find(class_='chosen')


@pytest.mark.parametrize(
    'value', ['abc', '-5', '1.5', '100000', pytest.param('9' * 4000, id='4000-digits')]
)
def test_invalid_count_is_reset_to_zero(client, cpu_hand, value):
    cpu_hand(ROCK)

    res = client.post('/', {'his': ROCK, 'won': value, 'draw': value, 'lost': value})

    assert res.status_int == 200
    assert counts(res) == {'won': '0', 'draw': '1', 'lost': '0'}


def test_page_is_standards_mode_html(client):
    res = client.get('/')

    assert res.text.startswith('<!DOCTYPE html>')
    assert res.html.html['lang'] == 'en'
    assert res.html.find('meta', attrs={'name': 'viewport'})


def test_only_your_hands_are_buttons(client, cpu_hand):
    """コンピュータの手を押してもフォームが送信されないようにします。"""
    cpu_hand(PAPER)

    res = client.post('/', {'his': ROCK})

    buttons = res.html.find_all('button')
    assert [b.get('name') for b in buttons] == ['his'] * 3
    assert res.html.find('img', alt='Computer: paper')


def test_images_have_hand_names_as_alt(client):
    res = client.get('/')

    alts = [img['alt'] for img in res.html.find_all('img')]
    assert alts == ['rock', 'scissors', 'paper']


def test_chosen_hand_is_marked(client, cpu_hand):
    cpu_hand(ROCK)

    res = client.post('/', {'his': PAPER})

    pressed = [b['value'] for b in res.html.find_all('button', class_='chosen')]
    assert pressed == [str(PAPER)]


def test_counts_have_text_labels(client):
    res = client.get('/')

    labels = [s['aria-label'] for s in res.html.find_all('span', role='img')]
    assert labels == ['won', 'draw', 'lost']


def test_reset_link_goes_to_top(client):
    res = client.post('/', {'won': 3})

    assert res.html.find('a', string='reset')['href'] == '/'


def test_count_stops_at_max(client, cpu_hand):
    cpu_hand(SCISSORS)

    res = client.post('/', {'his': ROCK, 'won': 99999})

    assert counts(res)['won'] == '99999'


@pytest.mark.parametrize(
    ('method', 'path', 'status'),
    [
        ('get', '/', 200),
        ('post', '/', 200),
        ('get', '/static/janken.css', 200),
        ('get', '/static/nope.png', 404),
        ('get', '/nope', 302),
        ('get', '/static/..', 403),
        ('put', '/', 405),
    ],
)
def test_security_headers(client, method, path, status):
    res = getattr(client, method)(path, status=status)

    assert res.headers['X-Content-Type-Options'] == 'nosniff'
    assert res.headers['X-Frame-Options'] == 'DENY'
    assert res.headers['Referrer-Policy'] == 'no-referrer'


def test_head_returns_headers_only(client):
    res = client.head('/')

    assert res.status_int == 200
    assert res.body == b''


def test_other_methods_are_not_allowed(client):
    client.put('/', status=405)
