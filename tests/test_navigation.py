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
