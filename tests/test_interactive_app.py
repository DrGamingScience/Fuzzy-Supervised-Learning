"""Kiểm thử giao diện ứng dụng người dùng cuối: Iris/Wine/Synthetic, che nhãn, ma trận N x C, PCA (APP-003)."""
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / 'app.py')


def test_iris_label_masking_blur_and_compare_all_five():
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox(key='data_source').select('iris').run(timeout=20)
    assert app.number_input(key='n_clusters').value == 3
    app.radio(key='supervision_mode').set_value(
        'Ma trận độ thuộc N × C (điền trực tiếp U/B)'
    ).run(timeout=20)
    assert any(caption.value == '0/150 điểm có chỉ dẫn' for caption in app.caption)
    app.number_input(key='mask_reveal_pct').set_value(20).run(timeout=20)
    assert any(caption.value == '30/150 điểm có chỉ dẫn' for caption in app.caption)
    assert (app.session_state['supervision_matrix_targets'] >= 0).sum() == 30
    app.selectbox(key='mask_strategy').select('random').run(timeout=20)
    app.number_input(key='mask_b_val').set_value(0.7).run(timeout=20)
    assert not app.exception and not app.error
    B = app.session_state['supervision_matrix_B']
    np.testing.assert_allclose(B[B > 0], np.full(30, 0.7))

    app.radio(key='mode').set_value('So sánh cả năm').run(timeout=20)
    app.button(key='run').click().run(timeout=30)
    assert not app.exception and not app.error
    exp = app.session_state['experiment']
    assert exp.X.shape == (150, 4)
    assert exp.B.shape == (150, 3)
    assert len(exp.results) == 5
    # Đánh giá trên tập bị che nhãn (unsupervised) phải có giá trị ARI & Jaccard hợp lệ
    for algo in exp.results:
        assert exp.reports[algo]['unsupervised']['ari'].value is not None
        assert exp.reports[algo]['unsupervised']['jaccard'].value is not None


@pytest.mark.parametrize('strategy, pct, count', [('stratified', 15, 27), ('random', 20, 36)])
def test_wine_cluster_change_reapplies_only_active_mask(strategy, pct, count):
    app = AppTest.from_file(APP, default_timeout=20).run()
    app.selectbox(key='data_source').select('wine').run()
    app.radio(key='mode').set_value('So sánh cả năm').run()
    app.selectbox(key='mask_strategy').select(strategy)
    app.number_input(key='mask_reveal_pct').set_value(pct)
    app.button(key='apply_label_mask').click().run()
    targets = app.session_state['supervision_matrix_targets'].copy()
    assert (targets >= 0).sum() == count
    B = app.session_state['supervision_matrix_B'].copy()
    for c in (4, 3):
        app.number_input(key='n_clusters').set_value(c).run()
        assert not app.error and not app.exception
        assert app.number_input(key='mask_reveal_pct').value == pct
        np.testing.assert_array_equal(app.session_state['supervision_matrix_targets'], targets)
        np.testing.assert_array_equal(app.session_state['supervision_matrix_B'],
                                      np.pad(B, ((0, 0), (0, c - 3))))
    app.button(key='reset_supervision').click().run()
    app.number_input(key='n_clusters').set_value(4).run()
    assert (app.session_state['supervision_matrix_targets'] == -1).all()


def test_wine_zscore_and_pca_visualization():
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox(key='data_source').select('wine').run(timeout=20)
    app.selectbox(key='preprocess_method').select('zscore').run(timeout=20)
    app.selectbox(key='algorithm').select('ssfcm').run(timeout=20)
    app.button(key='run').click().run(timeout=25)
    assert not app.exception and not app.error
    exp = app.session_state['experiment']
    assert exp.X.shape == (178, 13)
    np.testing.assert_allclose(exp.X.mean(axis=0), 0.0, atol=1e-10)
    assert exp.results['ssfcm'].membership.shape == (178, 3)


def test_ssmc_label_masking_and_manual_target():
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox(key='data_source').select('iris').run(timeout=20)
    app.selectbox(key='algorithm').select('ssmc').run(timeout=20)
    assert all(widget.key != 'mask_b_val' for widget in app.number_input)
    app.button(key='apply_label_mask').click().run(timeout=20)
    targets = app.session_state['supervision_matrix_targets']
    revealed = np.flatnonzero(targets >= 0)
    assert len(revealed) == 24

    point = revealed[0]
    target = (int(targets[point]) + 1) % 3
    key = f"supervision_editor_{app.session_state['editor_revision']}"
    app.session_state[key] = {
        'edited_rows': {0: {'target_cluster': target + 1}},
        'added_rows': [],
        'deleted_rows': [],
    }
    app.button(key='run').click().run(timeout=20)
    assert not app.exception and not app.error
    assert app.session_state['experiment'].targets[point] == target

    app.radio(key='supervision_mode').set_value(
        'Ma trận độ thuộc N × C (điền trực tiếp U/B)'
    ).run(timeout=20)
    app.selectbox(key='matrix_filter').select('Hiện toàn bộ N điểm').run(timeout=20)
    key = f"matrix_editor_{app.session_state['matrix_revision']}"
    app.session_state[key] = {
        'edited_rows': {int(point): {'Cụm đích': target + 1}},
        'added_rows': [],
        'deleted_rows': [],
    }
    app.button(key='run').click().run(timeout=20)
    assert not app.exception and not app.error
    assert app.session_state['experiment'].targets[point] == target


def test_matrix_supervision_multi_cell_and_sum_validation():
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox(key='algorithm').select('ssfcm').run(timeout=20)
    app.radio(key='supervision_mode').set_value('Ma trận độ thuộc N × C (điền trực tiếp U/B)').run(timeout=20)
    assert not app.exception

    # Điền nhiều ô trên cùng 1 hàng (điểm ID 1: B1=0.4, B2=0.3)
    mkey = f"matrix_editor_{app.session_state['matrix_revision']}"
    app.session_state[mkey] = {
        'edited_rows': {0: {'B1': 0.4, 'B2': 0.3}},
        'added_rows': [],
        'deleted_rows': [],
    }
    app.button(key='run').click().run(timeout=20)
    assert not app.exception and not app.error
    exp = app.session_state['experiment']
    np.testing.assert_allclose(exp.B[0], [0.4, 0.3])

    # Tổng hàng > 1 phải bị chặn
    mkey = f"matrix_editor_{app.session_state['matrix_revision']}"
    app.session_state[mkey] = {
        'edited_rows': {0: {'B1': 0.7, 'B2': 0.6}},
        'added_rows': [],
        'deleted_rows': [],
    }
    app.run(timeout=20)
    assert any('Tổng độ thuộc' in e.value for e in app.error)
    assert app.button(key='run').disabled


def test_manual_data_without_labels_and_custom_centers():
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox(key='data_source').select('manual').run(timeout=20)
    app.checkbox(key='manual_use_label').set_value(False).run(timeout=20)
    app.selectbox(key='init_mode').select('Tự nhập bảng tâm').run(timeout=20)
    app.button(key='run').click().run(timeout=20)
    assert not app.exception and not app.error
    exp = app.session_state['experiment']
    assert exp.reference is None
    assert exp.reports['fcm']['geometric']['silhouette'].value is not None
    assert exp.reports['fcm']['all']['ari'].value is None
