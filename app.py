"""Ứng dụng Phân cụm Mờ Bán giám sát chạy offline (Streamlit + Plotly).

Hỗ trợ nạp file CSV/Excel/TSV/JSON, dữ liệu mẫu có nhãn (20 điểm, Iris, Wine, Tổng hợp),
cơ chế che nhãn (blur) để kiểm thử, chỉnh sửa trực tiếp ma trận độ thuộc N × C,
xem từng vòng lặp và so sánh 5 thuật toán trên cùng điều kiện.
"""
from dataclasses import asdict, replace

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src.algorithms import Config
from src.data import demo_initial_centers
from src.datasets import (
    BUILTIN_DATASETS,
    PREPROCESSING_METHODS,
    extract_dataset_from_dataframe,
    load_builtin_dataset,
    load_tabular_file,
    make_sample_csv,
    make_sample_xlsx,
    mask_labels_for_supervision,
    preprocess_features,
)
from src.experiments import (
    export_zip,
    matrix_frame_from_supervision,
    parse_centers_table,
    run_experiment,
    supervision_from_matrix,
    supervision_from_rows,
)
from src.ui import (
    project_to_2d,
    render_comparison,
    render_metrics,
    render_snapshot,
    render_truth_comparison,
    request_signature,
)

st.set_page_config(page_title="Phân cụm mờ bán giám sát", page_icon="🔬", layout="wide")
st.title("Phân cụm mờ bán giám sát")

NAMES = {
    'fcm': 'FCM',
    'ssfcm': 'sSFCM (m > 1)',
    'ssfcm1': 'sSFCM (m = 1)',
    'esfcm': 'eSFCM',
    'ssmc': 'sSMC-FCM',
}

SOURCE_OPTIONS = {
    'paper_20': BUILTIN_DATASETS['paper_20'],
    'iris': BUILTIN_DATASETS['iris'],
    'wine': BUILTIN_DATASETS['wine'],
    'synthetic': BUILTIN_DATASETS['synthetic'],
    'upload': 'Tải file dữ liệu (CSV / Excel / TSV / JSON)',
    'manual': 'Nhập / chỉnh bảng dữ liệu trực tiếp',
}


def _default_supervision_rows(data_source: str, level: float) -> pd.DataFrame:
    if data_source == 'paper_20':
        return pd.DataFrame([
            dict(enabled=True, point_id=i, target_cluster=1, membership=level) for i in (9, 10)
        ])
    return pd.DataFrame(columns=['enabled', 'point_id', 'target_cluster', 'membership'])


def _rows_from_arrays(B: np.ndarray, targets: np.ndarray) -> pd.DataFrame:
    rows = []
    for i in range(len(B)):
        row_max = float(B[i].max()) if B.shape[1] else 0.0
        t = int(targets[i])
        if row_max > 0.0 or t >= 0:
            k = int(np.argmax(B[i])) if row_max > 0.0 else t
            rows.append(dict(
                enabled=True,
                point_id=i + 1,
                target_cluster=k + 1,
                membership=round(float(B[i, k]), 4),
            ))
    if not rows:
        return pd.DataFrame(columns=['enabled', 'point_id', 'target_cluster', 'membership'])
    return pd.DataFrame(rows)


def _sync_supervision_state(B: np.ndarray, targets: np.ndarray):
    st.session_state['supervision_rows'] = _rows_from_arrays(B, targets)
    st.session_state['supervision_matrix_B'] = np.array(B, dtype=float, copy=True)
    st.session_state['supervision_matrix_targets'] = np.array(targets, dtype=int, copy=True)
    st.session_state['supervision_matrix_base_B'] = np.array(B, dtype=float, copy=True)
    st.session_state['supervision_matrix_base_targets'] = np.array(targets, dtype=int, copy=True)
    st.session_state['editor_revision'] = st.session_state.get('editor_revision', 0) + 1
    st.session_state['matrix_revision'] = st.session_state.get('matrix_revision', 0) + 1


with st.sidebar:
    st.header('Thiết lập')
    data_source = st.selectbox(
        'Nguồn dữ liệu',
        list(SOURCE_OPTIONS),
        format_func=SOURCE_OPTIONS.get,
        key='data_source',
    )
    if data_source == 'synthetic':
        sc1, sc2 = st.columns(2)
        synth_n = sc1.number_input('Số điểm N', min_value=12, max_value=2000, value=120, step=10, key='synth_n')
        synth_d = sc2.number_input('Số chiều D', min_value=2, max_value=20, value=2, step=1, key='synth_d')
        sc3, sc4 = st.columns(2)
        synth_c = sc3.number_input('Số cụm sinh', min_value=2, max_value=8, value=3, step=1, key='synth_c')
        synth_std = sc4.number_input('Độ chồng lấn', min_value=0.1, max_value=5.0, value=1.3, step=0.1, key='synth_std')
        synth_seed = st.number_input('Seed sinh dữ liệu', min_value=0, max_value=2**32 - 1, value=42, key='synth_seed')

    preprocess_method = st.selectbox(
        'Tiền xử lý đặc trưng',
        list(PREPROCESSING_METHODS),
        format_func=PREPROCESSING_METHODS.get,
        key='preprocess_method',
    )

    st.divider()
    mode = st.radio('Chế độ', ['Chạy một thuật toán', 'So sánh cả năm'], key='mode')
    compare = mode == 'So sánh cả năm'
    algorithm = (
        st.selectbox('Thuật toán', list(NAMES), format_func=NAMES.get, key='algorithm')
        if not compare
        else 'fcm'
    )

# ---------------------------------------------------------------------------
# Nạp dữ liệu theo nguồn đã chọn
# ---------------------------------------------------------------------------
dataset_error = None
bundle = None

if data_source in ('paper_20', 'iris', 'wine'):
    bundle = load_builtin_dataset(data_source)
elif data_source == 'synthetic':
    try:
        bundle = load_builtin_dataset(
            'synthetic',
            n_samples=int(synth_n),
            n_features=int(synth_d),
            n_clusters=int(synth_c),
            cluster_std=float(synth_std),
            seed=int(synth_seed),
        )
    except ValueError as exc:
        dataset_error = str(exc)
elif data_source == 'upload':
    with st.expander('Tải file dữ liệu (CSV, Excel .xlsx, TSV/TXT, JSON)', expanded=True):
        dl1, dl2 = st.columns(2)
        dl1.download_button(
            'Tải file mẫu CSV (Iris)',
            data=make_sample_csv('iris'),
            file_name='mau_iris.csv',
            mime='text/csv',
            key='download_template_csv',
        )
        dl2.download_button(
            'Tải file mẫu Excel (Iris)',
            data=make_sample_xlsx('iris'),
            file_name='mau_iris.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            key='download_template_xlsx',
        )
        uploaded = st.file_uploader(
            'Chọn file dữ liệu từ máy tính',
            type=['csv', 'xlsx', 'xls', 'tsv', 'txt', 'json'],
            key='uploaded_data_file',
        )
        if uploaded is not None:
            try:
                raw_df = load_tabular_file(uploaded.getvalue(), uploaded.name)
                st.caption(f'Đã đọc `{uploaded.name}`: {len(raw_df)} dòng × {len(raw_df.columns)} cột.')
                all_cols = list(raw_df.columns)
                numeric_defaults = [
                    c for c in all_cols if pd.api.types.is_numeric_dtype(raw_df[c])
                ]
                non_numeric = [c for c in all_cols if c not in numeric_defaults]
                default_label = non_numeric[-1] if non_numeric else '(Không có nhãn thật)'
                label_choices = ['(Không có nhãn thật)'] + all_cols
                label_choice = st.selectbox(
                    'Cột nhãn thật (tùy chọn — dùng để che nhãn & đánh giá ARI/Jaccard)',
                    label_choices,
                    index=label_choices.index(default_label),
                    key='upload_label_col',
                )
                label_col = None if label_choice == '(Không có nhãn thật)' else label_choice
                default_features = [c for c in numeric_defaults if c != label_col]
                if not default_features:
                    default_features = [c for c in all_cols if c != label_col]
                feature_cols = st.multiselect(
                    'Các cột đặc trưng số (ma trận X)',
                    [c for c in all_cols if c != label_col],
                    default=default_features,
                    key='upload_feature_cols',
                )
                bundle = extract_dataset_from_dataframe(
                    raw_df, feature_cols, label_col=label_col, name=uploaded.name
                )
            except ValueError as exc:
                dataset_error = str(exc)
                st.error(dataset_error)
        else:
            st.info('Hãy tải lên file CSV/Excel/TSV/JSON (hoặc tải file mẫu phía trên để thử ngay).')
            dataset_error = 'Chưa tải file dữ liệu.'
elif data_source == 'manual':
    with st.expander('Nhập / chỉnh sửa trực tiếp bảng dữ liệu', expanded=True):
        if 'manual_data_df' not in st.session_state:
            st.session_state['manual_data_df'] = pd.DataFrame({
                'x': [1.0, 1.5, 2.0, 2.2, 6.0, 6.5, 7.0, 7.5],
                'y': [1.2, 1.8, 1.4, 2.1, 5.8, 6.2, 5.5, 6.4],
                'label': ['Nhóm A', 'Nhóm A', 'Nhóm A', 'Nhóm A', 'Nhóm B', 'Nhóm B', 'Nhóm B', 'Nhóm B'],
            })
        manual_df = st.data_editor(
            st.session_state['manual_data_df'],
            num_rows='dynamic',
            hide_index=True,
            width='stretch',
            key='manual_data_editor',
        )
        has_manual_label = st.checkbox('Dùng cột "label" làm nhãn tham chiếu', value=True, key='manual_use_label')
        try:
            fcols = [c for c in manual_df.columns if c != 'label']
            lcol = 'label' if (has_manual_label and 'label' in manual_df.columns) else None
            bundle = extract_dataset_from_dataframe(manual_df, fcols, label_col=lcol, name='Dữ liệu nhập tay')
        except ValueError as exc:
            dataset_error = str(exc)
            st.error(dataset_error)

if bundle is None:
    st.stop()

try:
    X = preprocess_features(bundle.X, preprocess_method)
except ValueError as exc:
    st.error(f'Lỗi tiền xử lý dữ liệu: {exc}')
    st.stop()

reference = bundle.reference
n_samples, n_features = X.shape
default_c = bundle.n_reference_classes if bundle.n_reference_classes and bundle.n_reference_classes >= 2 else 2

# Tự cập nhật số cụm mặc định khi đổi bộ dữ liệu
dataset_identity = (data_source, bundle.name, n_samples, n_features, default_c)
if st.session_state.get('active_dataset_identity') != dataset_identity:
    st.session_state['auto_mask_active'] = False
    st.session_state['active_dataset_identity'] = dataset_identity
    st.session_state['n_clusters'] = int(min(default_c, n_samples))
    if data_source == 'paper_20':
        lv = st.session_state.get('prior_level', 0.3)
        B_init = np.zeros((n_samples, 2), dtype=float)
        B_init[8:10, 0] = lv
        t_init = np.full(n_samples, -1, dtype=int)
        t_init[8:10] = 0
        _sync_supervision_state(B_init, t_init)
    else:
        _sync_supervision_state(np.zeros((n_samples, default_c), dtype=float), np.full(n_samples, -1, dtype=int))

with st.sidebar:
    nc_kwargs = dict(
        min_value=2,
        max_value=max(2, min(20, n_samples)),
        step=1,
        key='n_clusters',
    )
    if 'n_clusters' not in st.session_state:
        nc_kwargs['value'] = int(default_c)
    n_clusters = int(st.number_input('Số cụm C', **nc_kwargs))

    with st.expander('Thiết lập nâng cao'):
        m = 2.0
        mp = 4.0
        lam = 1.0
        if compare or algorithm in ('fcm', 'ssfcm', 'ssmc'):
            m = st.number_input('m / M', min_value=1.000001, value=2.0, step=0.1, key='m')
        if algorithm == 'ssfcm1':
            m = 1.0
            st.caption('m = 1: phần dư vào cụm gần nhất; hòa chọn cụm ID nhỏ nhất.')
        if compare or algorithm in ('ssfcm', 'ssfcm1', 'esfcm'):
            levels = [0.0, 0.3, 0.6]
            prior_lv = st.session_state.get('prior_level', 0.3)
            st.selectbox(
                'Preset B cho ID 9, 10 → cụm 1' if data_source == 'paper_20' else 'Mức B mặc định',
                levels,
                index=levels.index(prior_lv) if prior_lv in levels else 1,
                key='level',
            )
            st.caption('Muốn nhập mức B khác? Mở Giám sát và sửa từng ô B sau khi chọn preset.')
        if compare or algorithm == 'esfcm':
            lam = st.number_input('lambda', min_value=0.000001, value=1.0, step=0.1, key='lambda')
        if compare or algorithm == 'ssmc':
            def apply_mp_preset():
                st.session_state['m_prime'] = float(st.session_state['m_prime_preset'])
            st.selectbox('Preset M′', [4.0, 8.0], key='m_prime_preset', on_change=apply_mp_preset)
            mp = st.number_input('M′ nhập tay', min_value=1.000001, value=4.0, step=1.0, key='m_prime')
            st.caption('M′ ≥ M; M′ = M thu về FCM. M′ là số mũ ở ô được chỉ dẫn, khác B.')

        epsilon = st.number_input('epsilon (dịch chuyển tâm)', min_value=1e-12, value=1e-7, format='%.8g', key='epsilon', help='Dừng khi mọi tâm dịch chuyển không quá ngưỡng này.')
        max_iter = st.number_input('Giới hạn vòng', min_value=1, max_value=10000, value=500, key='max_iter')

        can_use_demo_centers = (data_source == 'paper_20' and n_clusters == 2 and preprocess_method == 'none')
        init_choices = (
            ['Tâm demo cố định', 'Lấy mẫu theo seed', 'Tự nhập bảng tâm']
            if can_use_demo_centers
            else ['Lấy mẫu theo seed', 'Tự nhập bảng tâm']
        )
        init_mode = st.selectbox('Khởi tạo', init_choices, key='init_mode')
        seed = st.number_input('Seed', min_value=0, max_value=2**32 - 1, value=42, key='seed', help='Cùng seed giúp lặp lại cách lấy mẫu.')
        if can_use_demo_centers:
            st.caption('Tâm demo: (2.7, 5), (9.1, 5), do dự án chọn. Dừng khi max dịch chuyển Euclid của tâm ≤ epsilon.')
        else:
            st.caption('Dừng khi max dịch chuyển Euclid của tâm ≤ epsilon.')

# Đồng bộ kích thước ma trận giám sát nếu người dùng đổi số cụm C
if (
    'supervision_matrix_B' not in st.session_state
    or st.session_state['supervision_matrix_B'].shape != (n_samples, n_clusters)
):
    # Chỉ tạo lại chỉ dẫn nếu người dùng đã áp dụng tỷ lệ trên bộ này.
    if st.session_state.get('auto_mask_active'):
        st.session_state['label_mask_requested'] = True
    _sync_supervision_state(
        np.zeros((n_samples, n_clusters), dtype=float),
        np.full(n_samples, -1, dtype=int),
    )

level = st.session_state.get('level', st.session_state.get('prior_level', 0.3))
if data_source == 'paper_20' and st.session_state.get('prior_level') != level:
    B_lv = np.zeros((n_samples, n_clusters), dtype=float)
    B_lv[8:10, 0] = level
    t_lv = np.full(n_samples, -1, dtype=int)
    t_lv[8:10] = 0
    _sync_supervision_state(B_lv, t_lv)
    st.session_state['prior_level'] = level
elif 'prior_level' not in st.session_state:
    st.session_state['prior_level'] = level

config = Config(
    algorithm=algorithm,
    n_clusters=n_clusters,
    m=m,
    m_prime=mp,
    lambda_=lam,
    epsilon=epsilon,
    max_iter=max_iter,
    seed=seed,
)
configs = (
    [replace(config, algorithm=a, m=1 if a == 'ssfcm1' else m) for a in NAMES]
    if compare
    else [config]
)

st.caption(
    f'Bộ dữ liệu: **{bundle.name}** • {n_samples} điểm × {n_features} chiều • {n_clusters} cụm • '
    f'{PREPROCESSING_METHODS[preprocess_method]}'
)


def load_demo():
    # Đặt lại cấu hình trước khi Streamlit tạo widget ở lượt chạy kế tiếp.
    st.session_state.update(
        data_source='paper_20', preprocess_method='none', mode='Chạy một thuật toán',
        algorithm='ssfcm', n_clusters=2, m=2.0, level=0.6, prior_level=0.6,
        epsilon=1e-7, max_iter=500, init_mode='Tâm demo cố định',
        active_dataset_identity=None, supervision_mode='Bảng danh sách gọn', start_demo=True,
    )


demo = st.session_state.pop('start_demo', False)
opening_results = demo or st.session_state.get('run', False)
# Streamlit 1.51 giữ tab cũ nếu chỉ đổi default. Tạo lại khối khi bấm chạy.
if opening_results:
    st.session_state['tab_offset'] = not st.session_state.get('tab_offset', False)
host = st.container() if st.session_state.get('tab_offset', False) else st
data_tab, supervision_tab, results_tab, compare_tab, guide_tab = host.tabs(
    ['Dữ liệu', 'Giám sát', 'Kết quả', 'So sánh', 'Hướng dẫn'],
    default='Kết quả' if opening_results else 'Dữ liệu',
)
with guide_tab:
    st.markdown('''### Tự đặt mức giám sát cho từng điểm

**Ví dụ mẫu — đặt điểm 9 vào cụm 1 với B = 0.75**

1. Ở thanh bên, chọn **Bộ 20 điểm bài báo → Chạy một thuật toán → sSFCM (m > 1)**. Giữ tâm demo. Chọn preset trước nếu cần, vì đổi preset sẽ thay các dòng đã sửa.
2. Mở **Giám sát → Chỉnh chỉ dẫn → Bảng danh sách gọn**. Tìm dòng ID 9 có sẵn. Nhấp đúp vào ô **B (độ thuộc)**, gõ `0.75` rồi nhấn **Enter**. Bỏ dấu **Bật** ở ID 10 nếu chỉ muốn giám sát điểm 9.

| Bật | ID điểm | Cụm đích | B (độ thuộc) |
| :--- | ---: | ---: | ---: |
| Có | 9 | 1 | 0.75 |
| Không | 10 | 1 | 0.30 |

3. Muốn thêm điểm khác, điền dòng trống cuối bảng, nhập ID và cụm từ 1, điền B rồi bật dòng. Mỗi ID chỉ xuất hiện một lần trong các dòng bật.
4. Bấm **Chạy thuật toán** ở thanh bên. Mở **Kết quả**, xem cột **U1** của ID 9 ở vòng cuối. Giá trị phải **từ 0.75 trở lên** vì B là mức tối thiểu, còn U là kết quả tính được.

#### Một điểm có chỉ dẫn cho nhiều cụm

Chọn **Giám sát → Chỉnh chỉ dẫn → Ma trận độ thuộc N × C**. Chọn **Hiện toàn bộ N điểm** hoặc thêm ID cần sửa trong bộ lọc trước khi nhập. Ví dụ, tại ID 9, đặt **B1 = 0.60** và **B2 = 0.25**, các ô B khác bằng 0. Tổng bằng 0.85, thuật toán phân bổ 0.15 còn lại. Nếu tổng vượt 1, giảm một ô rồi nhấn Enter.

#### Chọn đúng loại chỉ dẫn

- **sSFCM và eSFCM** dùng B từ 0 đến 1. Đặt mọi ô B của một điểm về 0 để bỏ cận dưới.
- **sSMC-FCM** dùng **Cụm đích**. Mở **Thiết lập nâng cao → M′ nhập tay**, chẳng hạn M = 2 và M′ = 8. M′ áp dụng chung cho các điểm có cụm đích. Khi chạy riêng, thuật toán bỏ qua B.
- **So sánh cả năm** dùng cả B và cụm đích. Trong ma trận, nếu bỏ trống cụm đích và có B dương, ứng dụng chọn cụm có B lớn nhất. Xóa cả cụm đích và đưa các ô B về 0 để bỏ toàn bộ chỉ dẫn cho một điểm.
- **FCM** bỏ qua chỉ dẫn. Chọn thuật toán bán giám sát trước khi nhập tay.

**Tránh mất thay đổi.** Chọn kiểu nhập và áp dụng che nhãn tự động trước khi sửa tay. Giữ nguyên kiểu nhập cho đến khi chạy. Đổi kiểu nhập, khôi phục preset hoặc áp dụng lại che nhãn có thể thay các giá trị vừa nhập.''')
    st.divider()
    st.subheader('Thử phân cụm 20 điểm')
    st.write('Demo thay thiết lập hiện tại bằng sSFCM (m = 2), B = 0.6 cho điểm 9 và 10 vào cụm 1. '
             'Tải ZIP trước nếu muốn giữ kết quả cũ.')
    st.button('Chạy demo 20 điểm', key='demo', on_click=load_demo)
    st.markdown('''
**1. Chọn dữ liệu** ở thanh bên. Với file riêng, chọn các cột số làm đặc trưng.
Tách cột nhãn nếu có. Dùng Z-score khi các đặc trưng khác đơn vị.

**2. Chọn thuật toán.** FCM là mốc so sánh. Với sSFCM hoặc eSFCM, nhập cận dưới B
trong Giám sát. Với sSMC-FCM, chọn cụm đích và đặt M′ trong Thiết lập nâng cao.

**3. Chạy thuật toán** rồi xem Kết quả. Kéo thanh vòng lặp để xem tâm và độ thuộc U.
Trong demo, U1 của điểm 9 và 10 xấp xỉ 0.6938. Chuyển sang FCM và chạy lại để thấy U1 giảm còn 0.1887.

**4. So sánh và lưu.** Chọn So sánh cả năm ở thanh bên, chạy lại và mở So sánh.
Tải ZIP ở cuối Kết quả để lưu bảng CSV và cấu hình JSON.
''')

with supervision_tab:
    can_generate_supervision = reference is not None and data_source != 'paper_20'
    targets_only = algorithm == 'ssmc' and not compare
    auto_tab, edit_tab = st.tabs(
        ['Tạo từ nhãn thật', 'Chỉnh chỉ dẫn'],
        default='Tạo từ nhãn thật' if can_generate_supervision else 'Chỉnh chỉ dẫn',
    )

def request_label_mask():
    st.session_state['label_mask_requested'] = True


with auto_tab:
    if not can_generate_supervision:
        st.info('Nguồn dữ liệu này dùng chỉ dẫn nhập tay. Mở tab Chỉnh chỉ dẫn.')
    else:
        mc1, mc2, *b_column, action_column = st.columns([1, 1.3, 1.2] if targets_only else [1, 1.3, 1, 1.2])
        reveal_pct = mc1.number_input(
            'Tỷ lệ tiết lộ (%)', min_value=0, max_value=100, value=15, step=5,
            key='mask_reveal_pct', on_change=request_label_mask
        )
        mask_strategy = mc2.selectbox(
            'Cách chọn điểm tiết lộ',
            ['stratified', 'random'],
            format_func=lambda s: 'Phân tầng đều theo lớp' if s == 'stratified' else 'Ngẫu nhiên',
            key='mask_strategy', on_change=request_label_mask,
        )
        mask_b_val = st.session_state.get('mask_b_val', 0.6)
        if targets_only:
            # Giữ mức B đã nhập khi người dùng quay lại thuật toán dùng B.
            st.session_state['mask_b_val'] = mask_b_val
            st.caption('sSMC-FCM lấy cụm đích từ nhãn được tiết lộ. Chỉnh M′ trong Thiết lập nâng cao.')
        else:
            mask_b_val = b_column[0].number_input(
                'Giá trị B tiết lộ', min_value=0.0, max_value=1.0, value=0.6, step=0.1,
                key='mask_b_val', on_change=request_label_mask
            )
        action_column.button(
            'Áp dụng che nhãn', key='apply_label_mask', width='stretch', on_click=request_label_mask
        )
        st.caption('Đổi thông số ở đây sẽ thay bộ chỉ dẫn hiện tại. Xem bộ mới ở tab Chỉnh chỉ dẫn.')
        if st.session_state.pop('label_mask_requested', False):
            try:
                B_masked, t_masked, rev_mask = mask_labels_for_supervision(
                    reference,
                    n_clusters=n_clusters,
                    reveal_ratio=float(reveal_pct) / 100.0,
                    membership_level=float(mask_b_val),
                    seed=int(seed),
                    strategy=mask_strategy,
                )
                _sync_supervision_state(B_masked, t_masked)
                st.session_state['auto_mask_active'] = True
                st.success(
                    f'Đã tiết lộ {int(rev_mask.sum())}/{n_samples} điểm ({int(rev_mask.sum()) / n_samples * 100:.1f}%); '
                    f'che nhãn {n_samples - int(rev_mask.sum())} điểm để thuật toán tự đoán.'
                )
            except ValueError as exc:
                st.error(str(exc))

with edit_tab:
    supervision_status = st.empty()
    if not compare and algorithm == 'fcm':
        st.info('FCM bỏ qua chỉ dẫn. Để tự nhập B, chọn sSFCM (m > 1) ở thanh bên. Để nhập cụm đích và M′, chọn sSMC-FCM.')
    elif targets_only:
        st.caption('Chọn Cụm đích cho mỗi điểm. Chỉnh M′ ở thanh bên → Thiết lập nâng cao.')
    else:
        st.caption('Nhập cận dưới B, tổng mỗi hàng ≤ 1. U là kết quả sau khi chạy. '
                   'Trong danh sách gọn, Cụm đích cho biết B áp dụng vào cụm nào.')
        st.caption('Nhấp đúp ô B (độ thuộc), nhập mức như 0.75 rồi nhấn Enter.')
    editor = st.expander('Chuẩn bị chỉ dẫn cho lần so sánh') if not compare and algorithm == 'fcm' else st.container()
    with editor:
        ctrl1, ctrl2 = st.columns([2.2, 1])
        supervision_mode = ctrl1.radio(
            'Kiểu chỉnh sửa giám sát',
            ['Bảng danh sách gọn', 'Ma trận độ thuộc N × C (điền trực tiếp U/B)'],
            horizontal=True,
            key='supervision_mode',
        )
        reset = ctrl2.button('Khôi phục preset', key='reset_supervision', width='stretch')
        if reset:
            st.session_state['auto_mask_active'] = False
            if data_source == 'paper_20':
                B_rst = np.zeros((n_samples, n_clusters), dtype=float)
                B_rst[8:10, 0] = level
                t_rst = np.full(n_samples, -1, dtype=int)
                t_rst[8:10] = 0
                _sync_supervision_state(B_rst, t_rst)
            else:
                _sync_supervision_state(
                    np.zeros((n_samples, n_clusters), dtype=float),
                    np.full(n_samples, -1, dtype=int),
                )

        supervision_error = None
        B = np.zeros((n_samples, n_clusters), dtype=float)
        targets = np.full(n_samples, -1, dtype=int)

        if supervision_mode == 'Bảng danh sách gọn':
            st.caption('Sửa dòng có sẵn hoặc thêm ID mới ở dòng trống cuối bảng. '
                       'Bỏ dấu Bật để bỏ qua dòng. Đổi preset hoặc thông số tạo tự động có thể thay các giá trị đã sửa.')
            if 'supervision_rows' not in st.session_state:
                st.session_state['supervision_rows'] = _default_supervision_rows(data_source, level)
                st.session_state['editor_revision'] = st.session_state.get('editor_revision', 0) + 1
            editor_key = f"supervision_editor_{st.session_state['editor_revision']}"
            rows = st.data_editor(
                st.session_state['supervision_rows'],
                key=editor_key,
                num_rows='dynamic',
                hide_index=True,
                width='stretch',
                column_config={
                    'enabled': st.column_config.CheckboxColumn('Bật', default=True),
                    'point_id': st.column_config.NumberColumn('ID điểm', min_value=1, max_value=n_samples, step=1, required=True),
                    'target_cluster': st.column_config.NumberColumn('Cụm đích', min_value=1, max_value=n_clusters, step=1, required=True),
                    'membership': None if targets_only else st.column_config.NumberColumn(
                        'B (độ thuộc)', min_value=0.0, max_value=1.0, step=0.1, required=True
                    ),
                },
            )
            if compare or algorithm != 'fcm':
                try:
                    B, targets = supervision_from_rows(
                        rows, n_samples, n_clusters, use_membership=not targets_only
                    )
                    st.session_state['supervision_matrix_B'] = B.copy()
                    st.session_state['supervision_matrix_targets'] = targets.copy()
                except ValueError as exc:
                    supervision_error = str(exc)
                    st.error(supervision_error)
        else:
            st.caption(
                'Chọn ID trong bộ lọc, rồi điền Cụm đích (sSMC).'
                if targets_only else
                'Chọn ID trong bộ lọc trước khi sửa. Ví dụ B1 = 0.60, B2 = 0.25, các ô B khác bằng 0. '
                'Tổng mỗi hàng tối đa 1. Nhấn Enter sau khi nhập từng ô.'
            )
            fcol1, fcol2 = st.columns([1.4, 2.0])
            matrix_filter = fcol1.selectbox(
                'Hiển thị dòng trong ma trận',
                ['Hiện điểm có chỉ dẫn hoặc ID đã chọn', 'Hiện toàn bộ N điểm'],
                index=1 if n_samples <= 40 else 0,
                key='matrix_filter',
            )
            base_B = st.session_state.get('supervision_matrix_base_B', st.session_state['supervision_matrix_B'])
            base_t = st.session_state.get('supervision_matrix_base_targets', st.session_state['supervision_matrix_targets'])
            active_ids = [i + 1 for i in range(n_samples) if base_B[i].max() > 0 or base_t[i] >= 0]

            if matrix_filter == 'Hiện toàn bộ N điểm':
                shown_ids = list(range(1, n_samples + 1))
            else:
                extra_ids = fcol2.multiselect(
                    'Chọn thêm ID điểm cần điền độ thuộc',
                    list(range(1, n_samples + 1)),
                    key='matrix_extra_ids',
                )
                shown_ids = sorted(set(active_ids) | set(extra_ids))
                if not shown_ids:
                    if can_generate_supervision:
                        st.info('Chọn ID để nhập tay hoặc sang Tạo từ nhãn thật để chọn tự động.')
                    else:
                        st.info('Chọn ID ở bộ lọc để nhập chỉ dẫn.')

            matrix_df = matrix_frame_from_supervision(base_B, base_t, point_ids=shown_ids)
            col_cfg = {
                'ID điểm': st.column_config.NumberColumn('ID điểm', disabled=True),
                'Cụm đích': st.column_config.NumberColumn('Cụm đích (sSMC)', min_value=1, max_value=n_clusters, step=1),
            }
            for k in range(n_clusters):
                col_cfg[f'B{k + 1}'] = None if targets_only else st.column_config.NumberColumn(
                    f'B{k + 1}', min_value=0.0, max_value=1.0, step=0.05, format='%.4f'
                )
            matrix_key = f"matrix_editor_{st.session_state.get('matrix_revision', 0)}"
            edited_matrix = st.data_editor(
                matrix_df,
                key=matrix_key,
                hide_index=True,
                width='stretch',
                column_config=col_cfg,
            )
            if compare or algorithm != 'fcm':
                try:
                    B_sub, t_sub = supervision_from_matrix(
                        edited_matrix, n_samples, n_clusters, use_membership=not targets_only
                    )
                    # Giữ nguyên các điểm không hiển thị trong bộ lọc, cập nhật phần đã chỉnh sửa
                    B = base_B.copy()
                    targets = base_t.copy()
                    for pid in shown_ids:
                        idx = pid - 1
                        B[idx] = B_sub[idx]
                        targets[idx] = t_sub[idx]
                    st.session_state['supervision_matrix_B'] = B.copy()
                    st.session_state['supervision_matrix_targets'] = targets.copy()
                except ValueError as exc:
                    supervision_error = str(exc)
                    st.error(supervision_error)

    current_B = st.session_state['supervision_matrix_B']
    current_targets = st.session_state['supervision_matrix_targets']
    guided_count = np.count_nonzero((current_B > 0).any(axis=1) | (current_targets >= 0))
    supervision_status.caption(f'{guided_count}/{n_samples} điểm có chỉ dẫn')

with data_tab:
    data_table = pd.DataFrame(X, columns=list(bundle.feature_names))
    data_table.insert(0, 'ID điểm', range(1, n_samples + 1))
    current_B_preview = st.session_state['supervision_matrix_B']
    current_t_preview = st.session_state['supervision_matrix_targets']
    revealed_preview = (current_B_preview.max(axis=1) > 0) | (current_t_preview >= 0)

    if reference is not None:
        ref_labels = [
            bundle.label_names[int(v)] if bundle.label_names is not None and int(v) < len(bundle.label_names)
            else f'Nhóm {int(v) + 1}'
            for v in reference
        ]
        data_table['Nhóm tham chiếu'] = ref_labels
        blur_view = st.checkbox(
            'Che nhãn các điểm chưa giám sát trên biểu đồ (chế độ Blur — giống góc nhìn thuật toán)',
            value=(data_source != 'paper_20'),
            key='blur_input_view',
        )
    else:
        blur_view = False

    x2_in, _, (xlab_in, ylab_in) = project_to_2d(
        X, None, bundle.feature_names, use_pca=(n_features > 2)
    )
    plot_in = pd.DataFrame({xlab_in: x2_in[:, 0], ylab_in: x2_in[:, 1], 'ID điểm': range(1, n_samples + 1)})
    if reference is not None:
        if blur_view:
            plot_in['Trạng thái nhãn'] = [
                f'Tiết lộ: {ref_labels[i]}' if revealed_preview[i] else 'Đã che (?)'
                for i in range(n_samples)
            ]
            color_col = 'Trạng thái nhãn'
            color_map = {'Đã che (?)': '#94a3b8'}
        else:
            plot_in['Nhóm tham chiếu'] = ref_labels
            color_col = 'Nhóm tham chiếu'
            color_map = None
        plot_in['Điểm chú ý'] = (
            ['ID 9/10' if i in (9, 10) else 'Điểm khác' for i in range(1, n_samples + 1)]
            if data_source == 'paper_20'
            else ['Có giám sát' if revealed_preview[i] else 'Bị che nhãn' for i in range(n_samples)]
        )
        fig_in = px.scatter(
            plot_in,
            x=xlab_in,
            y=ylab_in,
            color=color_col,
            symbol='Điểm chú ý',
            hover_data=['ID điểm'],
            text='ID điểm' if n_samples <= 35 else None,
            color_discrete_map=color_map,
        )
    else:
        fig_in = px.scatter(
            plot_in,
            x=xlab_in,
            y=ylab_in,
            hover_data=['ID điểm'],
            text='ID điểm' if n_samples <= 35 else None,
        )
    fig_in.update_traces(textposition='top center', marker_size=10 if n_samples <= 50 else 8)
    fig_in.update_layout(height=400, margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(fig_in, width='stretch', key='input_data_plot')
    st.dataframe(data_table, hide_index=True, width='stretch')
    st.caption(
        'Nhóm tham chiếu hoàn toàn tách khỏi X và chỉ dùng đánh giá sau khi chạy. '
        'ID điểm/cụm hiển thị từ 1.'
    )


# Tự nhập bảng tâm khởi tạo nếu người dùng chọn
centers_error = None
initial_centers = None
if init_mode == 'Tâm demo cố định' and can_use_demo_centers:
    initial_centers = demo_initial_centers()
elif init_mode == 'Tự nhập bảng tâm':
    with st.expander('Chỉnh sửa bảng tâm khởi tạo (C × D)', expanded=True):
        rng_preview = np.random.default_rng(int(seed))
        sample_idx = rng_preview.choice(n_samples, n_clusters, replace=False)
        default_centers_df = pd.DataFrame(X[sample_idx], columns=list(bundle.feature_names))
        default_centers_df.insert(0, 'Cụm', range(1, n_clusters + 1))
        edited_centers = st.data_editor(
            default_centers_df,
            hide_index=True,
            width='stretch',
            disabled=['Cụm'],
            key=f'centers_editor_{data_source}_{n_clusters}_{n_features}',
        )
        try:
            initial_centers = parse_centers_table(
                edited_centers, n_clusters, n_features, feature_cols=bundle.feature_names
            )
        except ValueError as exc:
            centers_error = str(exc)
            st.error(centers_error)

# ---------------------------------------------------------------------------
# PHẦN 3: Chạy thuật toán, Xem vòng lặp, Đối chiếu nhãn thật & So sánh
# ---------------------------------------------------------------------------
any_input_error = (supervision_error is not None) or (centers_error is not None)
signature = None if any_input_error else request_signature(X, configs, initial_centers, B, targets, reference)


with st.sidebar:
    run_clicked = st.button('Chạy thuật toán', type='primary', key='run',
                            disabled=any_input_error, width='stretch')
    if not compare and algorithm == 'fcm':
        st.caption('Muốn tự đặt mức giám sát? Chọn sSFCM (m > 1), rồi mở tab Giám sát.')
    else:
        st.caption('Mở tab Giám sát để sửa từng điểm. Xem ví dụ trong Hướng dẫn.')
    if any_input_error:
        st.error('Kiểm tra lại bảng giám sát hoặc tâm khởi tạo.')
    elif compare:
        st.caption(f'Có B ở {(B.max(axis=1) > 0).sum()} điểm · Có cụm đích ở {(targets >= 0).sum()} điểm')
    elif algorithm == 'fcm':
        st.caption('FCM dùng toàn bộ dữ liệu và bỏ qua chỉ dẫn.')
    else:
        count = (targets >= 0).sum() if algorithm == 'ssmc' else (B.max(axis=1) > 0).sum()
        st.caption(f'Đã chỉ dẫn {count}/{n_samples} điểm')

if run_clicked or demo:
    try:
        with st.spinner('Đang phân cụm…'):
            experiment = run_experiment(X, configs, initial_centers, B, targets, reference)
        st.session_state['experiment'] = experiment
        st.session_state['experiment_meta'] = dict(
            feature_names=bundle.feature_names,
            label_names=bundle.label_names,
            dataset_name=bundle.name,
            is_paper=(data_source == 'paper_20'),
        )
        st.session_state['result_signature'] = signature
        st.session_state['export_bytes'] = export_zip(experiment)
        st.session_state['run_revision'] = st.session_state.get('run_revision', 0) + 1
    except (ValueError, ArithmeticError) as exc:
        st.error(f'Không thể chạy: {exc}')

if 'experiment' in st.session_state:
    experiment = st.session_state['experiment']
    meta = st.session_state.get(
        'experiment_meta',
        dict(feature_names=bundle.feature_names, label_names=bundle.label_names, dataset_name=bundle.name, is_paper=True),
    )
    if signature != st.session_state['result_signature']:
        st.warning('Cấu hình hiện tại đã đổi. Kết quả bên dưới thuộc lần chạy trước; bấm Chạy để cập nhật.')
    with results_tab:
        st.subheader('Kết quả và diễn biến')
        name = render_snapshot(
            experiment,
            NAMES,
            st.session_state['run_revision'],
            feature_names=meta['feature_names'],
            label_names=meta['label_names'],
        )
        for warning in experiment.results[name].warnings:
            st.warning(warning)
        if name == 'ssmc' and meta.get('is_paper', False):
            st.caption('Đối chiếu nguồn: Table 3 (2021), M′=4, ID 17/19 in 0.11; công thức tại tâm công bố cho 0.10452.')
        render_metrics(experiment, name)
        if experiment.reference is not None:
            render_truth_comparison(experiment, name, meta['feature_names'], meta['label_names'])
        with st.expander('Cấu hình của kết quả đang xem'):
            st.json(dict(
                dữ_liệu=meta['dataset_name'],
                cấu_hình=asdict(experiment.results[name].config),
                tâm_khởi_tạo=experiment.initial_centers.tolist(),
            ))
        st.download_button(
            'Tải ZIP của lần chạy đang hiển thị',
            data=st.session_state['export_bytes'],
            file_name='ket_qua_phan_cum.zip',
            mime='application/zip',
            key='download_results',
        )

    if len(experiment.results) > 1:
        with compare_tab:
            render_comparison(experiment, NAMES)
else:
    results_tab.info('Bấm Chạy thuật toán ở thanh bên hoặc thử demo trong Hướng dẫn.')
if 'experiment' not in st.session_state or len(st.session_state['experiment'].results) == 1:
    compare_tab.info('Chọn So sánh cả năm ở thanh bên rồi bấm Chạy thuật toán.')
