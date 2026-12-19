"""Hiển thị dữ liệu, che nhãn, snapshot vòng lặp (mọi N, D, C) và đối chiếu hậu kiểm."""
from dataclasses import asdict
import hashlib
import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.decomposition import PCA
import streamlit as st

from src.experiments import align_predicted_labels, comparison_table
from src.metrics import supervision_mask

METRIC_NAMES = {
    'silhouette': 'Silhouette',
    'ch': 'Calinski–Harabasz',
    'db': 'Davies–Bouldin',
    'dunn': 'Dunn gốc',
    'pbm': 'PBM',
    'ari': 'ARI',
    'jaccard': 'Jaccard theo cặp',
}
SCOPES = {
    'geometric': 'Hình học — toàn bộ',
    'all': 'Nhãn — toàn bộ',
    'unsupervised': 'Nhãn — chưa giám sát (bị che)',
}
CLUSTER_PALETTE = [
    '#2563eb', '#ea580c', '#16a34a', '#9333ea', '#dc2626',
    '#0891b2', '#ca8a04', '#db2777', '#4f46e5', '#65a30d',
]


def request_signature(X, configs, initial_centers, B, targets, reference):
    data = dict(
        X=X.tolist(),
        configs=[asdict(c) for c in configs],
        initial_centers=None if initial_centers is None else initial_centers.tolist(),
        B=B.tolist(),
        targets=targets.tolist(),
        reference=None if reference is None else reference.tolist(),
    )
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def cluster_color_map(n_clusters: int) -> dict[str, str]:
    return {str(k + 1): CLUSTER_PALETTE[k % len(CLUSTER_PALETTE)] for k in range(n_clusters)}


def project_to_2d(
    X: np.ndarray,
    centers: np.ndarray | None = None,
    feature_names: tuple[str, ...] | list[str] | None = None,
    axis_x: int = 0,
    axis_y: int = 1,
    use_pca: bool = False,
):
    """Chuyển dữ liệu N × D (và tâm C × D) sang tọa độ 2D để trực quan hóa."""
    X = np.asarray(X, dtype=float)
    n, d = X.shape
    names = list(feature_names) if feature_names is not None else [f'x{j + 1}' for j in range(d)]
    if d == 1:
        x2 = np.column_stack([X[:, 0], np.zeros(n)])
        c2 = None if centers is None else np.column_stack([centers[:, 0], np.zeros(len(centers))])
        return x2, c2, (names[0], 'Trục phụ (0)')
    if d == 2 and not use_pca:
        c2 = None if centers is None else np.asarray(centers, dtype=float)[:, :2]
        return X[:, :2], c2, (names[0], names[1])
    if use_pca and d >= 2:
        pca = PCA(n_components=2)
        x2 = pca.fit_transform(X)
        c2 = None if centers is None else pca.transform(np.asarray(centers, dtype=float))
        var = pca.explained_variance_ratio_ * 100.0
        return x2, c2, (f'PC1 ({var[0]:.1f}%)', f'PC2 ({var[1]:.1f}%)')
    ax = int(axis_x) % d
    ay = int(axis_y) % d
    c2 = None if centers is None else np.asarray(centers, dtype=float)[:, [ax, ay]]
    return X[:, [ax, ay]], c2, (names[ax], names[ay])


def _projection_controls(d: int, feature_names: tuple[str, ...], key_prefix: str):
    """Điều khiển chọn phép chiếu 2D khi dữ liệu có nhiều hơn 2 chiều."""
    if d <= 2:
        return True if d == 2 else False, 0, min(1, d - 1), False
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        proj_mode = st.selectbox(
            'Hiển thị không gian 2D',
            ['Chiếu PCA 2D', 'Chọn 2 đặc trưng'],
            key=f'{key_prefix}_proj_mode',
        )
    use_pca = proj_mode == 'Chiếu PCA 2D'
    axis_x, axis_y = 0, 1
    if not use_pca:
        with c2:
            axis_x = st.selectbox(
                'Trục ngang',
                list(range(d)),
                format_func=lambda idx: feature_names[idx],
                index=0,
                key=f'{key_prefix}_axis_x',
            )
        with c3:
            axis_y = st.selectbox(
                'Trục dọc',
                list(range(d)),
                format_func=lambda idx: feature_names[idx],
                index=1,
                key=f'{key_prefix}_axis_y',
            )
    return use_pca, axis_x, axis_y, True


def render_metrics(experiment, name):
    st.subheader('Đánh giá kết quả cuối')
    st.caption(
        'Nhãn cứng = argmax U. Metrics luôn đánh giá vòng cuối; đổi vòng xem phía trên không tính lại metrics. '
        'Tâm hình học tính từ nhãn cứng.'
    )
    if experiment.reference is None:
        st.info('Dữ liệu hiện tại không có cột nhãn tham chiếu, nên chỉ tính 5 chỉ số hình học nội tại (ARI/Jaccard để N/A).')
    with st.expander('Cách đọc các chỉ số'):
        st.write('Silhouette, CH, Dunn và PBM càng lớn càng tốt khi đánh giá độ tách biệt '
                 'và độ gọn của cụm. Davies–Bouldin càng nhỏ càng tốt.')
        st.write('ARI đo mức đồng thuận với nhãn thật sau hiệu chỉnh ngẫu nhiên. '
                 'Jaccard so sánh các cặp điểm cùng cụm. Cả hai đạt 1 khi khớp hoàn toàn '
                 'trong trường hợp xác định.')
    rows = []
    for scope, metrics in experiment.reports[name].items():
        for metric, value in metrics.items():
            rows.append({
                'Phạm vi': SCOPES[scope],
                'Chỉ số': METRIC_NAMES[metric],
                'Giá trị': value.value,
                'Chiều tốt': 'Nhỏ hơn ↓' if value.direction == 'min' else 'Lớn hơn ↑',
                'Trạng thái': value.reason or 'Hợp lệ',
            })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')

    # Biểu đồ cột trực quan cho kết quả đang xem (tách thang đo ~[-1,1] và thang lớn CH/PBM)
    rep = experiment.reports[name]
    bounded_items = [
        ('Silhouette (↑)', rep['geometric']['silhouette'].value, 'Hình học'),
        ('Davies–Bouldin (↓)', rep['geometric']['db'].value, 'Hình học'),
        ('Dunn gốc (↑)', rep['geometric']['dunn'].value, 'Hình học'),
    ]
    if experiment.reference is not None:
        bounded_items.extend([
            ('ARI toàn bộ (↑)', rep['all']['ari'].value, 'Ngoại tại — Toàn bộ'),
            ('Jaccard toàn bộ (↑)', rep['all']['jaccard'].value, 'Ngoại tại — Toàn bộ'),
            ('ARI chưa GS (↑)', rep['unsupervised']['ari'].value, 'Ngoại tại — Bị che'),
            ('Jaccard chưa GS (↑)', rep['unsupervised']['jaccard'].value, 'Ngoại tại — Bị che'),
        ])
    bounded_rows = [
        {'Chỉ số': label, 'Giá trị': val, 'Nhóm': grp}
        for label, val, grp in bounded_items
        if val is not None
    ]
    if bounded_rows:
        left_m, right_m = st.columns([2.2, 1.0])
        with left_m:
            fig_m = px.bar(
                pd.DataFrame(bounded_rows),
                x='Chỉ số',
                y='Giá trị',
                color='Nhóm',
                text_auto='.3f',
                title='Biểu đồ chỉ số đánh giá (thang chuẩn)',
                color_discrete_map={
                    'Hình học': '#2563eb',
                    'Ngoại tại — Toàn bộ': '#0891b2',
                    'Ngoại tại — Bị che': '#16a34a',
                },
            )
            fig_m.update_traces(textposition='outside')
            fig_m.update_layout(height=320, margin=dict(l=10, r=10, t=40, b=10), legend_title_text='')
            st.plotly_chart(fig_m, width='stretch', key=f'metrics_bar_{name}')
        with right_m:
            ch_val = rep['geometric']['ch'].value
            pbm_val = rep['geometric']['pbm'].value
            st.markdown('**Chỉ số thang lớn (hình học)**')
            st.metric('Calinski–Harabasz (↑)', f'{ch_val:.2f}' if ch_val is not None else 'N/A')
            st.metric('PBM (↑)', f'{pbm_val:.2f}' if pbm_val is not None else 'N/A')


def render_comparison(experiment, names):
    st.subheader('So sánh cùng điều kiện')
    st.caption(
        'Cùng dữ liệu gốc và tâm đầu. B và M′ không có quy đổi tương đương. '
        'Không xếp hạng bằng J giữa các thuật toán.'
    )
    st.caption('FCM tính trên mọi điểm. Các thuật toán khác loại điểm có chỉ dẫn tương ứng '
               'ở cột chưa giám sát. Chỉ so sánh trực tiếp khi tập đánh giá trùng nhau.')
    table = comparison_table(experiment)
    columns = [
        'algorithm', 'n_iter', 'elapsed_seconds', 'stop_reason',
        'geometric.silhouette', 'geometric.ch', 'geometric.db', 'geometric.dunn', 'geometric.pbm',
        'all.ari', 'all.jaccard', 'unsupervised.ari', 'unsupervised.jaccard',
    ]
    table = table[columns].copy()
    table['algorithm'] = table['algorithm'].map(names)
    table = table.rename(columns={
        'algorithm': 'Thuật toán',
        'n_iter': 'Số vòng',
        'elapsed_seconds': 'Giây',
        'stop_reason': 'Dừng',
        **{f'geometric.{key}': label for key, label in METRIC_NAMES.items() if key not in ('ari', 'jaccard')},
        'all.ari': 'ARI tất cả',
        'all.jaccard': 'Jaccard tất cả',
        'unsupervised.ari': 'ARI chưa giám sát',
        'unsupervised.jaccard': 'Jaccard chưa giám sát',
    })
    st.dataframe(table, hide_index=True, width='stretch')

    # Biểu đồ cột nhóm so sánh trực quan 5 thuật toán
    c1, c2 = st.columns(2)
    with c1:
        geo_cols = ['Silhouette', 'Davies–Bouldin', 'Dunn gốc']
        geo_melt = table.melt(id_vars='Thuật toán', value_vars=geo_cols, var_name='Chỉ số', value_name='Giá trị').dropna()
        if not geo_melt.empty:
            fig_geo = px.bar(
                geo_melt,
                x='Thuật toán',
                y='Giá trị',
                color='Chỉ số',
                barmode='group',
                text_auto='.3f',
                title='So sánh Hình học nội tại (Silhouette ↑, DB ↓, Dunn ↑)',
                color_discrete_sequence=['#2563eb', '#ea580c', '#16a34a'],
            )
            fig_geo.update_traces(textposition='outside')
            fig_geo.update_layout(height=360, margin=dict(l=10, r=10, t=42, b=10), legend_title_text='')
            st.plotly_chart(fig_geo, width='stretch', key='compare_geo_chart')
    with c2:
        ext_cols = ['ARI tất cả', 'Jaccard tất cả', 'ARI chưa giám sát', 'Jaccard chưa giám sát']
        ext_melt = table.melt(id_vars='Thuật toán', value_vars=ext_cols, var_name='Chỉ số', value_name='Giá trị').dropna()
        if not ext_melt.empty:
            fig_ext = px.bar(
                ext_melt,
                x='Thuật toán',
                y='Giá trị',
                color='Chỉ số',
                barmode='group',
                text_auto='.3f',
                title='So sánh Ngoại tại: Toàn bộ vs Tập bị che nhãn (↑)',
                color_discrete_sequence=['#0891b2', '#6366f1', '#16a34a', '#ca8a04'],
            )
            fig_ext.update_traces(textposition='outside')
            fig_ext.update_layout(height=360, margin=dict(l=10, r=10, t=42, b=10), legend_title_text='')
            st.plotly_chart(fig_ext, width='stretch', key='compare_ext_chart')
        else:
            big_cols = ['Calinski–Harabasz', 'PBM']
            big_melt = table.melt(id_vars='Thuật toán', value_vars=big_cols, var_name='Chỉ số', value_name='Giá trị').dropna()
            if not big_melt.empty:
                fig_big = px.bar(
                    big_melt,
                    x='Thuật toán',
                    y='Giá trị',
                    color='Chỉ số',
                    barmode='group',
                    text_auto='.1f',
                    title='So sánh CH (↑) & PBM (↑)',
                    color_discrete_sequence=['#0891b2', '#9333ea'],
                )
                fig_big.update_traces(textposition='outside')
                fig_big.update_layout(height=360, margin=dict(l=10, r=10, t=42, b=10), legend_title_text='')
                st.plotly_chart(fig_big, width='stretch', key='compare_big_chart')


def render_truth_comparison(
    experiment,
    name: str,
    feature_names: tuple[str, ...] | list[str] | None = None,
    label_names: tuple[str, ...] | list[str] | None = None,
):
    """Mở nhãn thật sau khi chạy để đối chiếu trực quan điểm bị che đoán đúng hay nhầm."""
    if experiment.reference is None:
        return
    result = experiment.results[name]
    supervised = supervision_mask(name, len(experiment.X), experiment.B, experiment.targets)
    unsupervised = ~supervised
    aligned, mapping, acc_all = align_predicted_labels(experiment.reference, result.labels)
    correct = aligned == experiment.reference
    acc_unsup = float(correct[unsupervised].mean()) if unsupervised.any() else None

    st.subheader('Mở nhãn thật để đối chiếu (hậu kiểm)')
    st.caption(
        'Nhãn thật chỉ được mở SAU khi thuật toán chạy xong. Cụm dự đoán được gióng với nhãn thật bằng thuật toán Hungarian để đếm tỷ lệ đoán đúng.'
    )
    m1, m2, m3 = st.columns(3)
    m1.metric('Độ chính xác toàn bộ', f'{acc_all * 100:.1f}%')
    m2.metric(
        'Độ chính xác trên điểm bị che nhãn',
        f'{acc_unsup * 100:.1f}%' if acc_unsup is not None else 'N/A',
        help='Tỷ lệ đoán đúng riêng trên các điểm KHÔNG được cấp thông tin giám sát.',
    )
    m3.metric('Số điểm bị che / Tổng điểm', f'{int(unsupervised.sum())} / {len(experiment.X)}')

    d = experiment.X.shape[1]
    fnames = tuple(feature_names) if feature_names is not None else tuple(f'x{j + 1}' for j in range(d))
    use_pca = d > 2
    x2, _, (xlab, ylab) = project_to_2d(experiment.X, None, fnames, use_pca=use_pca)
    statuses = []
    for is_sup, is_ok in zip(supervised, correct):
        if is_sup and is_ok:
            statuses.append('Giám sát — Đúng')
        elif is_sup and not is_ok:
            statuses.append('Giám sát — Lệch')
        elif is_ok:
            statuses.append('Bị che — Đoán đúng')
        else:
            statuses.append('Bị che — Đoán nhầm')
    true_text = [
        label_names[int(v)] if label_names is not None and int(v) < len(label_names) else f'Lớp {int(v) + 1}'
        for v in experiment.reference
    ]
    frame = pd.DataFrame({
        xlab: x2[:, 0],
        ylab: x2[:, 1],
        'ID điểm': np.arange(1, len(experiment.X) + 1),
        'Nhãn thật': true_text,
        'Cụm dự đoán': [f'Cụm {int(v) + 1}' for v in result.labels],
        'Kết quả đối chiếu': statuses,
    })
    fig = px.scatter(
        frame,
        x=xlab,
        y=ylab,
        color='Kết quả đối chiếu',
        symbol='Nhãn thật',
        hover_data=['ID điểm', 'Nhãn thật', 'Cụm dự đoán'],
        color_discrete_map={
            'Bị che — Đoán đúng': '#16a34a',
            'Bị che — Đoán nhầm': '#dc2626',
            'Giám sát — Đúng': '#2563eb',
            'Giám sát — Lệch': '#f59e0b',
        },
    )
    fig.update_traces(marker_size=9)
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(fig, width='stretch', key=f'truth_plot_{name}')


def render_snapshot(experiment, names, revision, feature_names=None, label_names=None):
    name = st.selectbox('Kết quả đang xem', list(experiment.results), format_func=names.get, key='result_algorithm')
    result = experiment.results[name]
    ari = experiment.reports[name]['all']['ari'].value
    with st.container(border=True):
        columns = st.columns(5)
        columns[0].metric('Số điểm', len(experiment.X))
        columns[1].metric('Số cụm', result.membership.shape[1])
        columns[2].metric('Số vòng', result.n_iter)
        columns[3].metric('ARI toàn bộ', '—' if ari is None else f'{ari:.4f}')
        columns[4].metric('Trạng thái', 'Hội tụ' if result.stop_reason == 'epsilon' else 'Hết vòng')
    iteration = st.slider('Vòng lặp', 0, result.n_iter, value=result.n_iter, key=f'iteration_{revision}_{name}')
    snap = result.history[iteration]
    st.caption(
        f'Vòng {iteration}/{result.n_iter} • U tính từ đúng tâm đang hiển thị • trạng thái dừng: {result.stop_reason}'
    )

    n, d = experiment.X.shape
    fnames = tuple(feature_names) if feature_names is not None else (
        ('x', 'y') if d == 2 else tuple(f'x{j + 1}' for j in range(d))
    )
    use_pca, axis_x, axis_y, _ = _projection_controls(d, fnames, key_prefix=f'snap_{name}')
    x2, c2, (xlab, ylab) = project_to_2d(
        experiment.X, snap.centers, fnames, axis_x=axis_x, axis_y=axis_y, use_pca=(d > 2 and use_pca)
    )

    frame = pd.DataFrame({xlab: x2[:, 0], ylab: x2[:, 1]})
    frame['ID điểm'] = np.arange(1, n + 1)
    frame['Cụm'] = [str(v + 1) for v in snap.membership.argmax(axis=1)]
    show_text = 'ID điểm' if n <= 35 else None
    fig = px.scatter(
        frame,
        x=xlab,
        y=ylab,
        color='Cụm',
        text=show_text,
        hover_data=['ID điểm'],
        color_discrete_map=cluster_color_map(snap.membership.shape[1]),
    )
    fig.update_traces(textposition='top center', marker_size=10 if n <= 50 else 8)
    fig.add_trace(go.Scatter(
        x=c2[:, 0],
        y=c2[:, 1],
        mode='markers+text',
        marker=dict(symbol='x', size=16, color='black', line=dict(width=2)),
        text=[f'Tâm {k + 1}' for k in range(len(c2))],
        textposition='top center',
        name='Tâm cụm',
    ))
    supervised = supervision_mask(name, n, experiment.B, experiment.targets)
    if supervised.any():
        fig.add_trace(go.Scatter(
            x=x2[supervised, 0],
            y=x2[supervised, 1],
            mode='markers',
            marker=dict(symbol='diamond-open', size=18 if n <= 50 else 13, color='black', line=dict(width=1.8)),
            name='Có giám sát',
        ))
    fig.update_layout(height=460, margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(fig, width='stretch', key=f'result_plot_{name}')

    membership = pd.DataFrame(snap.membership, columns=[f'U{k + 1}' for k in range(snap.membership.shape[1])])
    membership.insert(0, 'ID điểm', np.arange(1, n + 1))
    membership['Cụm cứng'] = snap.membership.argmax(axis=1) + 1
    st.dataframe(membership, hide_index=True, width='stretch', key='membership_table')

    centers = pd.DataFrame(snap.centers, columns=list(fnames))
    centers.insert(0, 'Cụm', range(1, len(centers) + 1))
    st.dataframe(centers, hide_index=True, width='stretch', key='centers_table')

    st.metric('J của vòng đang xem', f'{snap.objective:.8g}')
    st.caption('J chỉ theo dõi hội tụ của thuật toán này. Vòng 0 dùng tâm khởi tạo; hòa nhãn cứng chọn cụm ID nhỏ nhất.')
    history = pd.DataFrame([
        dict(Vòng=s.iteration, J=s.objective, Dịch_chuyển_tâm=s.center_shift)
        for s in result.history
    ]).set_index('Vòng')
    left, right = st.columns(2)
    with left:
        st.caption('Hàm mục tiêu J')
        st.line_chart(history[['J']])
    with right:
        st.caption('Dịch chuyển tâm lớn nhất (Euclid)')
        st.line_chart(history[['Dịch_chuyển_tâm']])
    return name
