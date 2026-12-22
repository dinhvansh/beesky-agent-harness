"""Business checks for the local, synthetic form only."""
from pathlib import Path
from playwright.sync_api import expect

def scenario(page,actions):
    page.goto(Path('request.html').resolve().as_uri())
    send=page.get_by_role('button',name='Gửi đề nghị')
    msg=page.get_by_role('status')
    send.click()
    expect(msg).to_have_text('Vui lòng chọn phòng ban')
    actions.append('missing team')
    page.locator('#team').click()
    page.get_by_role('button',name='Kế toán').click()
    page.get_by_label('Điểm đến').fill('   ')
    send.click()
    expect(msg).to_have_text('Vui lòng nhập điểm đến')
    actions.append('whitespace rejected')
    page.get_by_label('Điểm đến').fill('Đà Nẵng')
    send.click()
    expect(msg).to_have_text('Đã gửi đề nghị')
    actions.append('client-side success')
    page.get_by_role('button',name='Làm lại').click()
    expect(msg).to_be_empty()
    expect(page.get_by_label('Điểm đến')).to_have_value('')
    actions.append('reset')
