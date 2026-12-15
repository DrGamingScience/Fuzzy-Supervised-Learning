"""Kiểm thử ma trận giám sát N x C, bảng tâm tùy chỉnh và gióng nhãn hậu kiểm (APP-002)."""
import numpy as np
import pandas as pd
import pytest

from src.algorithms import Config
from src.experiments import (
    align_predicted_labels,
    matrix_frame_from_supervision,
    parse_centers_table,
    run_experiment,
    supervision_from_matrix,
)
from src.ui import request_signature


def test_supervision_from_matrix_multi_cell_and_targets():
    df = pd.DataFrame({
        'ID điểm': [1, 3, 5],
        'B1': [0.4, 0.0, 0.2],
        'B2': [0.3, 0.8, 0.0],
        'B3': [0.0, 0.1, 0.0],
        'Cụm đích': pd.array([None, None, 3], dtype='Int64'),
    })
    B, targets = supervision_from_matrix(df, n=6, c=3)
    assert B.shape == (6, 3)
    np.testing.assert_allclose(B[0], [0.4, 0.3, 0.0])
    np.testing.assert_allclose(B[2], [0.0, 0.8, 0.1])
    np.testing.assert_allclose(B[4], [0.2, 0.0, 0.0])
    assert targets[0] == 0  # argmax of [0.4, 0.3, 0.0]
    assert targets[2] == 1  # argmax of [0.0, 0.8, 0.1]
    assert targets[4] == 2  # explicit target_cluster = 3 -> index 2
    assert targets[1] == -1 and targets[3] == -1 and targets[5] == -1

    roundtrip = matrix_frame_from_supervision(B, targets, point_ids=[1, 3, 5])
    B2, t2 = supervision_from_matrix(roundtrip, n=6, c=3)
    np.testing.assert_allclose(B2, B)
    np.testing.assert_array_equal(t2, targets)


def test_supervision_from_matrix_validation_errors():
    bad_sum = pd.DataFrame({'ID điểm': [1], 'B1': [0.7], 'B2': [0.5]})
    with pytest.raises(ValueError, match='Tổng độ thuộc'):
        supervision_from_matrix(bad_sum, n=4, c=2)

    bad_neg = pd.DataFrame({'ID điểm': [1], 'B1': [-0.1], 'B2': [0.5]})
    with pytest.raises(ValueError, match=r'\[0, 1\]'):
        supervision_from_matrix(bad_neg, n=4, c=2)

    dup_id = pd.DataFrame({'ID điểm': [2, 2], 'B1': [0.3, 0.2], 'B2': [0.0, 0.0]})
    with pytest.raises(ValueError, match='bị lặp'):
        supervision_from_matrix(dup_id, n=4, c=2)


def test_parse_centers_table_and_errors():
    df = pd.DataFrame({'Cụm': [1, 2, 3], 'f1': [0.0, 5.0, 10.0], 'f2': [1.0, 2.0, 3.0]})
    V = parse_centers_table(df, c=3, d=2, feature_cols=['f1', 'f2'])
    assert V.shape == (3, 2)
    np.testing.assert_allclose(V[1], [5.0, 2.0])

    with pytest.raises(ValueError, match='đúng 3 hàng'):
        parse_centers_table(df.iloc[:2], c=3, d=2, feature_cols=['f1', 'f2'])


def test_align_predicted_labels_handles_permutation():
    ref = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2])
    pred = np.array([2, 2, 2, 0, 0, 1, 1, 1, 1])  # permuted + 1 error
    aligned, mapping, acc = align_predicted_labels(ref, pred)
    assert mapping[2] == 0 and mapping[0] == 1 and mapping[1] == 2
    assert acc == pytest.approx(8 / 9)
    assert aligned.tolist() == [0, 0, 0, 1, 1, 2, 2, 2, 2]


def test_request_signature_and_experiment_without_reference():
    X = np.array([[0.0, 0.0], [0.2, 0.1], [5.0, 5.0], [5.2, 4.9], [10.0, 0.0], [10.1, 0.2]])
    cfg = Config(algorithm='ssfcm', n_clusters=3, seed=42)
    B = np.zeros((6, 3))
    B[0, 0] = 0.6
    targets = np.array([0, -1, -1, -1, -1, -1])
    sig = request_signature(X, [cfg], None, B, targets, None)
    assert isinstance(sig, str) and len(sig) == 64
    exp = run_experiment(X, [cfg], None, B, targets, reference=None)
    assert exp.reference is None
    assert exp.reports['ssfcm']['geometric']['silhouette'].value is not None
    assert exp.reports['ssfcm']['all']['ari'].value is None
