from pathlib import Path
from playwright.sync_api import expect

def scenario(page, actions):
    page.goto(Path('preview.html').resolve().as_uri())
    for label, score in [('Đủ hồ sơ',6),('Sửa lấn API',5),('Commit mới',4),('CI lỗi, thiếu review',4)]:
        button=page.get_by_role('button',name=label,exact=True)
        button.tap() if page.viewport_size['width']<1000 else button.click()
        expect(page.locator('#count')).to_have_text(f'{score} / 6')
        actions.append(label)
    box=page.get_by_role('checkbox').first
    box.click()
    expect(page.locator('#count')).to_have_text('3 / 6')
    box.focus()
    page.keyboard.press('Space')
    expect(page.locator('#count')).to_have_text('4 / 6')
    actions.append('click + Space')
    expect(page.locator('#issues')).to_contain_text('CI')
    expect(page.locator('#issues')).to_contain_text('Nhờ người khác')
