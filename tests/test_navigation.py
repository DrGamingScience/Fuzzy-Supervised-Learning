import pytest
from streamlit.testing.v1 import AppTest


def test_demo_and_results():
    app = AppTest.from_file('app.py', default_timeout=30).run()
    assert [t.label for t in app.tabs] == [
        'Dữ liệu', 'Giám sát', 'Tạo từ nhãn thật', 'Chỉnh chỉ dẫn',
        'Kết quả', 'So sánh', 'Hướng dẫn',
    ]
    app.selectbox(key='data_source').select('iris').run()
    app.button(key='demo').click().run()
    assert not app.exception
    result = app.session_state['experiment'].results['ssfcm']
    assert result.membership[8, 0] == pytest.approx(.693818, abs=1e-6)
    assert any(m.label == 'ARI toàn bộ' and m.value == '1.0000' for m in app.metric)
    app.radio(key='mode').set_value('So sánh cả năm').run()
    assert any('đã đổi' in w.value for w in app.warning)
    app.button(key='run').click().run()
    assert not app.exception
    assert len(app.session_state['experiment'].results) == 5
    comparison = next(tab for tab in app.tabs if tab.label == 'So sánh')
    assert any('FCM tính' in c.value for c in comparison.caption)


def test_custom_guidance_example():
    app = AppTest.from_file('app.py', default_timeout=30).run()
    guidance = next(tab for tab in app.tabs if tab.label == 'Hướng dẫn')
    assert any('B1 = 0.60' in m.value and 'M′ nhập tay' in m.value for m in guidance.markdown)
    app.selectbox(key='algorithm').select('ssfcm').run()
    editor = next(tab for tab in app.tabs if tab.label == 'Chỉnh chỉ dẫn')
    assert any('0.75' in caption.value for caption in editor.caption)
    key = f"supervision_editor_{app.session_state['editor_revision']}"
    app.session_state[key] = {
        'edited_rows': {0: {'membership': .75}, 1: {'enabled': False}},
        'added_rows': [], 'deleted_rows': [],
    }
    app.button(key='run').click().run()
    exp = app.session_state['experiment']
    assert exp.B[8, 0] == .75 and exp.B.sum() == .75
    assert exp.results['ssfcm'].membership[8, 0] >= .75

    # Sửa tiếp sau một lượt chạy, giữ chỉ dẫn khi tab Giám sát render lại.
    app.session_state[key] = {
        'edited_rows': {0: {'membership': .4}, 1: {'enabled': False}},
        'added_rows': [], 'deleted_rows': [],
    }
    app.button(key='run').click().run()
    assert app.session_state['experiment'].B[8, 0] == .4
