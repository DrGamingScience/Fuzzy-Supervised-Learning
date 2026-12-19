import pytest
from streamlit.testing.v1 import AppTest


def test_demo_and_results():
    app = AppTest.from_file('app.py', default_timeout=30).run()
    assert [t.label for t in app.tabs] == ['Dữ liệu', 'Giám sát', 'Kết quả', 'So sánh', 'Hướng dẫn']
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
    assert any('FCM tính' in c.value for c in app.tabs[3].caption)


def test_custom_guidance_example():
    app = AppTest.from_file('app.py', default_timeout=30).run()
    assert any('B1 = 0.60' in m.value and 'M′ nhập tay' in m.value for m in app.tabs[4].markdown)
    app.selectbox(key='algorithm').select('ssfcm').run()
    assert any('0.75' in info.value for info in app.tabs[1].info)
    key = f"supervision_editor_{app.session_state['editor_revision']}"
    app.session_state[key] = {
        'edited_rows': {0: {'membership': .75}, 1: {'enabled': False}},
        'added_rows': [], 'deleted_rows': [],
    }
    app.button(key='run').click().run()
    exp = app.session_state['experiment']
    assert exp.B[8, 0] == .75 and exp.B.sum() == .75
    assert exp.results['ssfcm'].membership[8, 0] >= .75
