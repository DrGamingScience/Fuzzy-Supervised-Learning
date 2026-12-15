"""Kiểm thử nạp dữ liệu đa định dạng, bộ mẫu, tiền xử lý và che nhãn (APP-001)."""
import json

import numpy as np
import pandas as pd
import pytest

from src.datasets import (
    extract_dataset_from_dataframe,
    load_builtin_dataset,
    load_tabular_file,
    make_sample_csv,
    make_sample_xlsx,
    mask_labels_for_supervision,
    preprocess_features,
)


def test_builtin_datasets_shapes_and_separation():
    paper = load_builtin_dataset('paper_20')
    assert paper.X.shape == (20, 2) and paper.reference.shape == (20,)
    assert paper.n_reference_classes == 2

    iris = load_builtin_dataset('iris')
    assert iris.X.shape == (150, 4) and iris.reference.shape == (150,)
    assert iris.n_reference_classes == 3

    wine = load_builtin_dataset('wine')
    assert wine.X.shape == (178, 13) and wine.reference.shape == (178,)
    assert wine.n_reference_classes == 3

    synth = load_builtin_dataset('synthetic', n_samples=90, n_features=5, n_clusters=4, seed=7)
    assert synth.X.shape == (90, 5) and synth.reference.shape == (90,)
    assert synth.n_reference_classes == 4


def test_load_tabular_csv_xlsx_tsv_json_and_errors():
    csv_bytes = make_sample_csv('iris')
    df_csv = load_tabular_file(csv_bytes, 'iris_sample.csv')
    assert df_csv.shape == (150, 5) and 'label' in df_csv.columns

    xlsx_bytes = make_sample_xlsx('iris')
    df_xlsx = load_tabular_file(xlsx_bytes, 'iris_sample.xlsx')
    assert df_xlsx.shape == (150, 5) and list(df_xlsx.columns) == list(df_csv.columns)

    tsv_bytes = df_csv.head(10).to_csv(index=False, sep='\t').encode('utf-8')
    df_tsv = load_tabular_file(tsv_bytes, 'mini.tsv')
    assert df_tsv.shape == (10, 5)

    json_bytes = json.dumps(df_csv.head(8).to_dict(orient='records')).encode('utf-8')
    df_json = load_tabular_file(json_bytes, 'mini.json')
    assert df_json.shape == (8, 5)

    with pytest.raises(ValueError, match='rỗng'):
        load_tabular_file(b'', 'empty.csv')
    with pytest.raises(ValueError, match='chưa được hỗ trợ'):
        load_tabular_file(b'abc', 'bad.parquet')


def test_extract_dataset_prevents_label_leakage_and_handles_missing():
    df = pd.DataFrame({
        'f1': [1.0, 2.0, 3.0, 4.0],
        'f2': [5.0, 6.0, 7.0, 8.0],
        'cls': ['A', 'A', 'B', 'B'],
    })
    bundle = extract_dataset_from_dataframe(df, ['f1', 'f2'], label_col='cls')
    assert bundle.X.shape == (4, 2)
    assert bundle.label_names == ('A', 'B')
    assert bundle.reference.tolist() == [0, 0, 1, 1]

    unlabeled = extract_dataset_from_dataframe(df, ['f1', 'f2'], label_col=None)
    assert unlabeled.reference is None and unlabeled.label_names is None

    with pytest.raises(ValueError, match='rò nhãn'):
        extract_dataset_from_dataframe(df, ['f1', 'cls'], label_col='cls')

    bad_df = df.copy()
    bad_df.loc[1, 'f1'] = np.nan
    with pytest.raises(ValueError, match='rỗng hoặc không phải số'):
        extract_dataset_from_dataframe(bad_df, ['f1', 'f2'])


def test_preprocess_features_none_zscore_minmax_and_constant_column():
    X = np.array([[1.0, 5.0], [3.0, 5.0], [5.0, 5.0]])
    np.testing.assert_allclose(preprocess_features(X, 'none'), X)

    z = preprocess_features(X, 'zscore')
    assert z[:, 0].mean() == pytest.approx(0.0, abs=1e-12)
    assert z[:, 0].std() == pytest.approx(1.0, abs=1e-12)
    np.testing.assert_allclose(z[:, 1], 0.0)

    mm = preprocess_features(X, 'minmax')
    np.testing.assert_allclose(mm[:, 0], [0.0, 0.5, 1.0])
    np.testing.assert_allclose(mm[:, 1], 0.0)


def test_mask_labels_for_supervision_stratified_and_zero():
    iris = load_builtin_dataset('iris')
    B0, t0, m0 = mask_labels_for_supervision(iris.reference, n_clusters=3, reveal_ratio=0.0)
    assert B0.sum() == 0 and (t0 == -1).all() and not m0.any()

    B, targets, revealed = mask_labels_for_supervision(
        iris.reference, n_clusters=3, reveal_ratio=0.1, membership_level=0.7, seed=42, strategy='stratified'
    )
    assert B.shape == (150, 3)
    assert revealed.sum() == 15  # 5 điểm mỗi lớp
    for cls in range(3):
        cls_revealed = revealed & (iris.reference == cls)
        assert cls_revealed.sum() == 5
        assert np.all(targets[cls_revealed] == cls)
        assert np.allclose(B[cls_revealed, cls], 0.7)
    assert np.all(targets[~revealed] == -1)
    assert np.all(B[~revealed] == 0.0)
    assert np.all(B.sum(axis=1) <= 1.0)

    with pytest.raises(ValueError, match='số cụm C'):
        mask_labels_for_supervision(iris.reference, n_clusters=2, reveal_ratio=0.1)
