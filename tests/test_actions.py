from jeeves_desktop.actions import handle
def test_help(): assert 'open youtube' in handle('help')
def test_blocked(): assert 'Blocked' in handle('delete everything')
def test_time(): assert 'It is' in handle('time')
