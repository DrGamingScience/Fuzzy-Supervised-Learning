"""Từ thư mục gốc chạy python -m reports.table6 để tái lập Bảng 6."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.algorithms import ALGORITHMS, Config
from src.datasets import load_builtin_dataset, mask_labels_for_supervision, preprocess_features
from src.experiments import align_predicted_labels, run_experiment
from src.metrics import external_metrics


def measurements():
    for dataset, scaling, lam in [('iris', 'none', 1.0), ('wine', 'zscore', 0.2)]:
        data = load_builtin_dataset(dataset)
        X = preprocess_features(data.X, scaling)
        y = data.reference
        for seed in range(30):
            B, targets, revealed = mask_labels_for_supervision(y, 3, 0.15, 0.6, seed)
            hidden = ~revealed
            configs = [
                Config(algorithm=name, n_clusters=3, seed=seed, m_prime=8,
                       m=1 if name == 'ssfcm1' else 2, lambda_=lam)
                for name in ALGORITHMS
            ]
            # A dùng bộ lấy mẫu của ứng dụng. B chỉ lấy tâm từ điểm đã tiết lộ.
            means = np.array([X[targets == j].mean(axis=0) for j in range(3)])
            for scenario, centers in [('A', None), ('B', means)]:
                experiment = run_experiment(X, configs, centers, B, targets, y)
                for name, result in experiment.results.items():
                    report = experiment.reports[name]
                    # Cùng tập bị che cho cả FCM. Gióng nhãn toàn bộ để hậu kiểm.
                    scores = external_metrics(y[hidden], result.labels[hidden])
                    aligned, _, _ = align_predicted_labels(y, result.labels)
                    yield dict(
                        scenario=scenario, dataset=dataset, algorithm=name, seed=seed,
                        n_hidden=int(hidden.sum()),
                        silhouette=report['geometric']['silhouette'].value,
                        ari_hidden=scores['ari'].value, jaccard_hidden=scores['jaccard'].value,
                        accuracy_hidden_pct=100 * np.mean(aligned[hidden] == y[hidden]),
                        ari_all=report['all']['ari'].value,
                    )


if __name__ == '__main__':
    runs = pd.DataFrame(measurements())
    runs.to_csv(Path(__file__).with_suffix('.csv'), index=False, lineterminator='\n')
    metrics = ['silhouette', 'ari_hidden', 'jaccard_hidden', 'accuracy_hidden_pct', 'ari_all']
    groups = runs.groupby(['scenario', 'dataset', 'algorithm'], sort=False)[metrics]
    # Độ lệch chuẩn mô tả trên toàn bộ 30 lần chạy, mẫu số 30.
    summary = pd.concat({'mean': groups.mean(), 'std': groups.std(ddof=0)}, axis=1)
    print(summary.to_string(float_format='{:.4f}'.format))
