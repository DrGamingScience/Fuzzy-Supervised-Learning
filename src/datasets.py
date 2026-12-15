"""Nạp dữ liệu đa định dạng, bộ mẫu có nhãn, tiền xử lý và che nhãn (label masking).

Mọi hàm đều tách biệt hoàn toàn ma trận đặc trưng X khỏi nhãn tham chiếu y
để đảm bảo không rò nhãn trong phân cụm bán giám sát.
"""
from dataclasses import dataclass
import io
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_iris, load_wine, make_blobs

from src.data import load_paper_data

BUILTIN_DATASETS = {
    'paper_20': 'Bộ 20 điểm bài báo (2D, 2 cụm)',
    'iris': 'Iris chuẩn (150 điểm, 4 chiều, 3 lớp)',
    'wine': 'Wine chuẩn (178 điểm, 13 chiều, 3 lớp)',
    'synthetic': 'Dữ liệu tổng hợp (tùy chỉnh N, D, C)',
}

PREPROCESSING_METHODS = {
    'none': 'Giữ nguyên tọa độ gốc',
    'zscore': 'Chuẩn hóa Z-score (trung bình 0, độ lệch chuẩn 1)',
    'minmax': 'Chuẩn hóa Min-Max về [0, 1]',
}


@dataclass(frozen=True)
class DatasetBundle:
    """Gói dữ liệu đã tách riêng đặc trưng X và nhãn tham chiếu (nếu có)."""

    name: str
    X: np.ndarray
    feature_names: tuple[str, ...]
    reference: np.ndarray | None
    label_names: tuple[str, ...] | None
    description: str

    @property
    def n_samples(self) -> int:
        return int(self.X.shape[0])

    @property
    def n_features(self) -> int:
        return int(self.X.shape[1])

    @property
    def n_reference_classes(self) -> int | None:
        if self.reference is None:
            return None
        return int(len(np.unique(self.reference)))


def load_builtin_dataset(
    key: str,
    *,
    n_samples: int = 120,
    n_features: int = 2,
    n_clusters: int = 3,
    cluster_std: float = 1.2,
    seed: int = 42,
) -> DatasetBundle:
    """Tải một trong các bộ dữ liệu mẫu tích hợp sẵn (offline 100%)."""
    if key == 'paper_20':
        X, y = load_paper_data()
        return DatasetBundle(
            name='Bộ 20 điểm bài báo',
            X=X,
            feature_names=('x', 'y'),
            reference=y,
            label_names=('Nhóm 1', 'Nhóm 2'),
            description='Bộ 20 điểm 2D dị hướng vuông góc từ Endo et al. (2009) & Khang et al. (2021).',
        )
    if key == 'iris':
        raw = load_iris()
        return DatasetBundle(
            name='Iris',
            X=np.asarray(raw.data, dtype=np.float64),
            feature_names=('sepal_length', 'sepal_width', 'petal_length', 'petal_width'),
            reference=np.asarray(raw.target, dtype=np.int64),
            label_names=tuple(str(v) for v in raw.target_names),
            description='Bộ Iris (150 mẫu, 4 đặc trưng, 3 loài hoa); hai loài Versicolor & Virginica chồng lấn tự nhiên.',
        )
    if key == 'wine':
        raw = load_wine()
        return DatasetBundle(
            name='Wine',
            X=np.asarray(raw.data, dtype=np.float64),
            feature_names=tuple(str(v) for v in raw.feature_names),
            reference=np.asarray(raw.target, dtype=np.int64),
            label_names=tuple(f'Lớp {i + 1}' for i in range(len(raw.target_names))),
            description='Bộ Wine (178 mẫu, 13 đặc trưng hóa lý, 3 giống rượu); nên bật chuẩn hóa Z-score.',
        )
    if key == 'synthetic':
        if n_samples < 4 or n_features < 1 or n_clusters < 2 or n_clusters > n_samples:
            raise ValueError('Tham số sinh dữ liệu tổng hợp không hợp lệ (N >= 4, D >= 1, 2 <= C <= N).')
        if not np.isfinite(cluster_std) or cluster_std <= 0:
            raise ValueError('Độ chồng lấn (cluster_std) phải là số dương hữu hạn.')
        X, y = make_blobs(
            n_samples=int(n_samples),
            n_features=int(n_features),
            centers=int(n_clusters),
            cluster_std=float(cluster_std),
            random_state=int(seed),
        )
        return DatasetBundle(
            name=f'Tổng hợp ({n_samples} điểm, {n_features}D, {n_clusters} cụm)',
            X=np.asarray(X, dtype=np.float64),
            feature_names=tuple(f'f{j + 1}' for j in range(int(n_features))),
            reference=np.asarray(y, dtype=np.int64),
            label_names=tuple(f'Cụm thật {k + 1}' for k in range(int(n_clusters))),
            description='Dữ liệu cụm Gaussian tổng hợp có nhãn thật để thử nghiệm che nhãn.',
        )
    raise ValueError(f'Bộ dữ liệu mẫu không hợp lệ: {key}')


def load_tabular_file(content: bytes, filename: str) -> pd.DataFrame:
    """Đọc file dữ liệu dạng bảng từ bytes (CSV, TSV/TXT, XLSX, JSON)."""
    if not content:
        raise ValueError('File tải lên rỗng.')
    suffix = Path(filename).suffix.lower()
    stream = io.BytesIO(content)
    try:
        if suffix == '.csv':
            try:
                df = pd.read_csv(stream, encoding='utf-8-sig')
            except UnicodeDecodeError:
                stream.seek(0)
                df = pd.read_csv(stream, encoding='latin-1')
        elif suffix in ('.tsv', '.txt'):
            try:
                df = pd.read_csv(stream, sep=None, engine='python', encoding='utf-8-sig')
            except UnicodeDecodeError:
                stream.seek(0)
                df = pd.read_csv(stream, sep=None, engine='python', encoding='latin-1')
        elif suffix in ('.xlsx', '.xls'):
            df = pd.read_excel(stream, engine='openpyxl')
        elif suffix == '.json':
            df = pd.read_json(stream)
        else:
            raise ValueError(
                f'Định dạng "{suffix or "(không có đuôi)"}" chưa được hỗ trợ. '
                'Hãy dùng CSV, Excel (.xlsx), TSV/TXT hoặc JSON.'
            )
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f'Không thể đọc file "{filename}": {exc}') from exc

    if not isinstance(df, pd.DataFrame) or df.empty or len(df.columns) == 0:
        raise ValueError(f'File "{filename}" không chứa dữ liệu bảng hợp lệ.')
    df.columns = [str(col).strip() for col in df.columns]
    return df


def extract_dataset_from_dataframe(
    df: pd.DataFrame,
    feature_cols: list[str] | tuple[str, ...],
    label_col: str | None = None,
    name: str = 'Dữ liệu người dùng',
) -> DatasetBundle:
    """Tách cột đặc trưng số X và cột nhãn tham chiếu (tùy chọn) từ DataFrame."""
    if not isinstance(df, pd.DataFrame) or len(df) < 2:
        raise ValueError('Bảng dữ liệu phải có ít nhất 2 dòng.')
    cols = [str(c) for c in feature_cols]
    if not cols:
        raise ValueError('Cần chọn ít nhất 1 cột đặc trưng số cho X.')
    if len(set(cols)) != len(cols):
        raise ValueError('Danh sách cột đặc trưng bị trùng nhau.')
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f'Không tìm thấy cột đặc trưng: {", ".join(missing)}.')
    if label_col is not None and label_col in cols:
        raise ValueError('Cột nhãn tham chiếu không được nằm trong các cột đặc trưng X (tránh rò nhãn).')

    numeric_frame = df[cols].apply(pd.to_numeric, errors='coerce')
    if numeric_frame.isna().any().any():
        bad_cols = [c for c in cols if numeric_frame[c].isna().any()]
        raise ValueError(f'Các cột đặc trưng có giá trị rỗng hoặc không phải số: {", ".join(bad_cols)}.')
    X = numeric_frame.to_numpy(dtype=np.float64, copy=True)
    if not np.isfinite(X).all():
        raise ValueError('Ma trận đặc trưng X chứa giá trị vô cực (Inf).')

    reference = None
    label_names = None
    if label_col is not None:
        if label_col not in df.columns:
            raise ValueError(f'Không tìm thấy cột nhãn tham chiếu "{label_col}".')
        raw_labels = df[label_col]
        if raw_labels.isna().any() or (raw_labels.astype(str).str.strip() == '').any():
            raise ValueError(f'Cột nhãn "{label_col}" có giá trị rỗng.')
        uniques, inverse = np.unique(raw_labels.astype(str).str.strip().to_numpy(), return_inverse=True)
        reference = inverse.astype(np.int64)
        label_names = tuple(str(v) for v in uniques)

    return DatasetBundle(
        name=name,
        X=X,
        feature_names=tuple(cols),
        reference=reference,
        label_names=label_names,
        description=f'Dữ liệu tùy chỉnh ({len(X)} điểm, {len(cols)} đặc trưng).',
    )


def preprocess_features(X: np.ndarray, method: str = 'none') -> np.ndarray:
    """Tiền xử lý đặc trưng X: giữ nguyên, chuẩn hóa Z-score hoặc Min-Max."""
    arr = np.array(X, dtype=np.float64, copy=True)
    if arr.ndim != 2 or min(arr.shape, default=0) == 0 or not np.isfinite(arr).all():
        raise ValueError('X phải là ma trận 2D hữu hạn, không rỗng.')
    if method == 'none':
        return arr
    if method == 'zscore':
        mean = arr.mean(axis=0)
        std = arr.std(axis=0)
        safe_std = np.where(std > 0, std, 1.0)
        return np.where(std > 0, (arr - mean) / safe_std, 0.0)
    if method == 'minmax':
        low = arr.min(axis=0)
        span = arr.max(axis=0) - low
        safe_span = np.where(span > 0, span, 1.0)
        return np.where(span > 0, (arr - low) / safe_span, 0.0)
    raise ValueError(f'Phương pháp chuẩn hóa không hợp lệ: {method}')


def mask_labels_for_supervision(
    reference: np.ndarray,
    n_clusters: int,
    reveal_ratio: float,
    membership_level: float = 0.6,
    seed: int = 42,
    strategy: str = 'stratified',
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Che (blur) phần lớn nhãn thật, chỉ tiết lộ tỷ lệ nhỏ làm chỉ dẫn giám sát.

    Trả về (B, targets, revealed_mask):
    - B: ma trận (N, C) có B[i, y_i] = membership_level tại điểm được tiết lộ, còn lại 0.
    - targets: vector (N,) có y_i tại điểm tiết lộ, -1 tại điểm bị che nhãn.
    - revealed_mask: vector bool (N,) đánh dấu điểm được tiết lộ nhãn.
    """
    y = np.asarray(reference)
    if y.ndim != 1 or len(y) == 0:
        raise ValueError('Nhãn tham chiếu phải là vector 1D không rỗng.')
    if not np.isfinite(reveal_ratio) or not 0.0 <= float(reveal_ratio) <= 1.0:
        raise ValueError('Tỷ lệ tiết lộ nhãn phải nằm trong [0, 1].')
    if not np.isfinite(membership_level) or not 0.0 <= float(membership_level) <= 1.0:
        raise ValueError('Mức độ thuộc B phải nằm trong [0, 1].')
    if strategy not in ('stratified', 'random'):
        raise ValueError('Chiến lược lấy mẫu chỉ nhận "stratified" hoặc "random".')

    n = len(y)
    c = int(n_clusters)
    if c < 2 or c > n:
        raise ValueError('Số cụm C phải nằm trong [2, N].')

    _, encoded = np.unique(y, return_inverse=True)
    n_classes = int(encoded.max()) + 1
    if float(reveal_ratio) > 0.0 and n_classes > c:
        raise ValueError(
            f'Dữ liệu có {n_classes} lớp nhãn thật nhưng số cụm C = {c}. '
            'Hãy tăng số cụm C >= số lớp thật để tiết lộ nhãn theo lớp.'
        )

    B = np.zeros((n, c), dtype=np.float64)
    targets = np.full(n, -1, dtype=np.int64)
    revealed = np.zeros(n, dtype=bool)
    if float(reveal_ratio) == 0.0:
        return B, targets, revealed

    rng = np.random.default_rng(int(seed))
    if strategy == 'stratified':
        chosen_indices = []
        for cls in range(n_classes):
            cls_idx = np.flatnonzero(encoded == cls)
            count = int(round(len(cls_idx) * float(reveal_ratio)))
            count = max(1, min(len(cls_idx), count))
            chosen_indices.append(rng.choice(cls_idx, size=count, replace=False))
        selected = np.concatenate(chosen_indices)
    else:
        total = max(1, min(n, int(round(n * float(reveal_ratio)))))
        selected = rng.choice(n, size=total, replace=False)

    selected = np.sort(selected)
    revealed[selected] = True
    targets[selected] = encoded[selected]
    B[selected, encoded[selected]] = float(membership_level)
    return B, targets, revealed


def make_sample_dataframe(dataset_key: str = 'iris') -> pd.DataFrame:
    """Tạo DataFrame mẫu có cột đặc trưng và cột nhãn thật để người dùng tải về tham khảo."""
    bundle = load_builtin_dataset(dataset_key)
    df = pd.DataFrame(bundle.X, columns=list(bundle.feature_names))
    if bundle.reference is not None:
        if bundle.label_names is not None:
            df['label'] = [bundle.label_names[int(v)] for v in bundle.reference]
        else:
            df['label'] = bundle.reference
    return df


def make_sample_csv(dataset_key: str = 'iris') -> bytes:
    """Xuất bộ dữ liệu mẫu ra CSV UTF-8 BOM."""
    return make_sample_dataframe(dataset_key).to_csv(index=False).encode('utf-8-sig')


def make_sample_xlsx(dataset_key: str = 'iris') -> bytes:
    """Xuất bộ dữ liệu mẫu ra Excel (.xlsx)."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        make_sample_dataframe(dataset_key).to_excel(writer, index=False, sheet_name='data')
    return output.getvalue()
