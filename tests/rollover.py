"""Run with Python Playwright, Chromium and a local server on port 8241."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = os.getenv('TRACKER_URL', 'http://127.0.0.1:8241/')
KEY = 'irr-tracker-v1'


def seed(years, settings=None):
    data = dict(accounts=[dict(id='a', name='Synthetic'), dict(id='b', name='New')],
                years=years, settings=settings or {}, scenarios=[])
    p.evaluate('(args) => localStorage.setItem(args[0], JSON.stringify(args[1]))', [KEY, data])
    p.reload()


def state():
    return p.evaluate('key => JSON.parse(localStorage.getItem(key))', KEY)


def tab(name):
    p.click(f'[data-tab="{name}"]')


def add(year, manual=False):
    if manual:
        p.click('[onclick="App.addYear()"]')
    else:
        p.select_option('#en-year-select', '__new__')
    p.fill('#m-input', str(year))
    p.click('#m-ok')


def published():
    tab('overview')
    with p.expect_download() as result:
        p.click('[onclick="App.exportCSV()"]')
    csv = Path(result.value.path()).read_text()
    output = [p.inner_text('#ov-' + key) for key in ['stats', 'table', 'accounts', 'bench-chips']]
    tab('analysis')
    return [csv, *output, p.inner_text('#an-use-current'), p.input_value('#an-start')]


def press(method):
    p.click(f'[onclick="App.{method}()"]')


def run():
    base = dict(start=100, deposits=0, ending=110, asOf='2026-12-31', entries={'a': dict(dep=0, end=110)})
    seed({'2026': base})
    before = published()
    assert '10.01%' in before[0], before
    original = state()['years']
    tab('entry')
    add(2027)
    press('saveEntryProgress')
    p.reload()
    after = published()
    print('Blank rollover', after[0], after[-2:])
    assert before == after and original == state()['years']
    tab('entry')
    assert p.input_value('#en-year-select') == '2027'
    press('finalizeEntryYear')
    p.click('#m-cancel')
    assert state()['years'] == original
    p.fill('.en-end[data-id=a]', '119')
    p.reload()
    tab('entry')
    assert p.input_value('.en-end[data-id=a]') == '119'
    p.fill('.en-end[data-id=a]', '121')
    p.fill('#en-asof', '2027-12-31')
    press('saveEntryProgress')
    p.reload()
    assert published() == before
    tab('entry')
    assert p.input_value('.en-end[data-id=a]') == '121'
    assert p.input_value('.en-account-start[data-id=a]') == '110'
    press('finalizeEntryYear')
    final = published()
    print('Finalized', final[0], final[-2:])
    assert final[0].count('2027,110,0,0,121,11,') == 1 and final[-1] == '121'
    assert '2027' in final[-2] and '121' in final[3]
    p.reload()
    assert published() == final
    tab('entry')
    p.fill('.en-end[data-id=a]', '999')
    press('saveEntryProgress')
    p.reload()
    assert published() == final
    tab('entry')
    add(2028)
    press('discardNewYear')
    p.click('#m-ok')
    assert '2028' not in state()['settings']['entryDrafts'] and published() == final
    print('Existing draft isolated and new draft discarded')

    seed({'2025': dict(start=80, deposits=7, ending=100, entries={'a': dict(dep=7, end=100)}),
          '2026': base}, {'expandedYears': {'2025': True}})
    history = published()
    tab('entry')
    add(2027)
    p.select_option('#en-year-select', '2025')
    assert p.input_value('.en-dep[data-id=a]') == '7'
    p.select_option('#en-year-select', '2027')
    p.fill('.en-end[data-id=a]', '121')
    p.fill('.en-dep[data-id=b]', '5')
    p.fill('.en-end[data-id=b]', '45')
    press('finalizeEntryYear')
    assert '2027' not in state()['years'] and published() == history
    tab('entry')
    assert p.input_value('.en-account-start[data-id=b]') == '40'
    p.check('.en-start-confirm[data-id=b]')
    press('lockEntryYear')
    assert state()['years']['2027']['locked']
    result = published()
    assert '2027,150,40,5,166,11,' in result[0], result
    assert 'Portfolio total only' in result[2] and state()['years']['2025']['deposits'] == 7
    print('Deposit window, confirmation, adjustment and lock passed')

    legacy = dict(start=67, deposits=33, ending=100, entries=None)
    seed({'2024': legacy, '2026': base}, {'entryDrafts': {'2027': dict(entries={'a': dict(end=142)})}})
    tab('entry')
    assert p.input_value('.en-end[data-id=a]') == '142'
    tab('overview')
    add(2025, True)
    assert '2025' not in state()['years'] and p.input_value('#ed-start') == '100'
    p.click('[onclick*="App.cancelEdit"]')
    add(2025, True)
    p.fill('#ed-dep', '9')
    p.click('[onclick*="App.saveEdit"]')
    p.reload()
    years = state()['years']
    assert years['2024'] == dict(legacy, asOf='2024-12-31') and years['2025']['deposits'] == 9
    print('Legacy totals, migration, draft recovery and manual save/cancel passed')


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    p = browser.new_page()
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.set_default_timeout(3500)
    p.goto(URL)
    print(p.inner_text('#app-version'))
    run()
    assert not errors, errors
    browser.close()
