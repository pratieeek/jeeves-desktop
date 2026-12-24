from jeeves_desktop.actions import handle, normalize
def test_help(): assert 'open youtube' in handle('help')
def test_blocked(): assert 'Blocked' in handle('delete everything')
def test_time(): assert 'It is' in handle('time')
def test_hinglish_open(): assert normalize('youtube kholo') == 'open youtube'
def test_hinglish_time(): assert 'It is' in handle('kitne baje')
def test_hinglish_volume(): assert normalize('awaaz badhao') == 'volume up'

from jeeves_desktop.engine import plan
from jeeves_desktop.actions import handle as h2
def test_plan_multi(): assert plan('open youtube and search bgmi then time')==['open youtube','search bgmi','time']
def test_workflow(): assert plan('study mode')[0]=='open youtube'
def test_note(): assert 'Note saved' in h2('note hello jeeves')
def test_date(): assert 'Today is' in h2('date')
