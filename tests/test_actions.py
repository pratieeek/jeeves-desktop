from jeeves_desktop.actions import handle, normalize
def test_help(): assert 'open youtube' in handle('help')
def test_blocked(): assert 'Blocked' in handle('delete everything')
def test_time(): assert 'It is' in handle('time')
def test_hinglish_open(): assert normalize('youtube kholo') == 'open youtube'
def test_hinglish_time(): assert 'It is' in handle('kitne baje')
def test_hinglish_volume(): assert normalize('awaaz badhao') == 'volume up'
