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
    def count():
        return page.evaluate("JSON.parse(sessionStorage.getItem('lab-requests') || '[]').length")
    assert count() == 1
    send.dblclick()
    page.reload()
    assert count() == 1
    actions.append('double submit persisted once after reload')
    def submit():
        page.locator('#team').click()
        page.get_by_role('button',name='Kế toán').click()
        page.get_by_label('Điểm đến').fill('Đà Nẵng')
        send.click()
        expect(msg).to_have_text('Đã gửi đề nghị')
    submit()
    assert count() == 1
    page.get_by_role('button',name='Làm lại').click()
    submit()
    assert count() == 2
    actions.append('explicit new draft saved independently')
    page.get_by_role('button',name='Làm lại').click()
    expect(msg).to_be_empty()
    expect(page.get_by_label('Điểm đến')).to_have_value('')
    actions.append('reset')
