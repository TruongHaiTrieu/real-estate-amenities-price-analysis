import os
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

MODEL_PATH = "xgb_model.json"
data_path = Path.cwd().parents[1] / "data/process/hcm.csv"

def train_and_get_pipeline(csv_path=data_path):
    df = pd.read_csv(csv_path)
    
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
    # 1. LÀM SẠCH AN TOÀN (KHÔNG LỌC CỨNG DIỆN TÍCH ĐỂ TRÁNH MẤT MẪU)
    df_clean = df[~np.isinf(df['area'])].copy()
    
    # Chỉ bỏ các mẫu diện tích phi lý (<= 0m²)
    df_clean = df_clean[df_clean['area'] > 0].copy()

    # Điền giá trị missing cho các biến tiện ích
    count_cols = [c for c in df_clean.columns if c.startswith('count_')]
    dist_cols = [c for c in df_clean.columns if c.startswith('dist_')]
    df_clean[count_cols] = df_clean[count_cols].fillna(0)
    df_clean[dist_cols] = df_clean[dist_cols].fillna(10000.0)

    # Chỉ lọc đơn giá hợp lệ (> 0)
    df_clean = df_clean[df_clean['price_per_m2_millions'] > 0].copy()

    # Bảo vệ phân tầng: Giữ loại hình BĐS có tối thiểu 2 mẫu
    type_counts = df_clean['property_type'].value_counts()
    valid_types = type_counts[type_counts >= 2].index
    df_clean = df_clean[df_clean['property_type'].isin(valid_types)].copy()

    # 2. FEATURE ENGINEERING CHỦ ĐẠO: CHUYỂN AREA SANG LOG_AREA
    df_clean['log_area'] = np.log1p(df_clean['area'])

    # Loại bỏ 'area' gốc để tránh đa cộng tuyến, chỉ cho XGBoost học trên 'log_area'
    ignore_cols = ['id', 'address', 'Ma_BDS', 'total_price_millions', 'price_per_m2_millions', 'area']
    feature_cols = [c for c in df_clean.columns if c not in ignore_cols]

    X = df_clean[feature_cols].copy()
    y = np.log1p(df_clean['price_per_m2_millions'])

    # Ép kiểu dữ liệu chuẩn cho XGBoost
    for col in X.columns:
        if col in ['property_type', 'district', 'Quan_Huyen'] or X[col].dtype == 'object':
            X[col] = X[col].astype('category')
        else:
            X[col] = pd.to_numeric(X[col], errors='coerce')

    # 3. CHIA TẬP TRAIN / TEST PHÂN TẦNG
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=0.15, 
        random_state=42, 
        stratify=df_clean['property_type']
    )

    print(f"ℹ️ Dữ liệu nạp thành công: {len(df_clean)} mẫu | Train: {len(X_train)} | Test: {len(X_test)}")

    # 4. HUẤN LUYỆN MÔ HÌNH XGBOOST
    model = xgb.XGBRegressor(
        n_estimators=400,
        learning_rate=0.03,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.5,
        reg_lambda=1.5,
        tree_method="hist",
        enable_categorical=True,
        random_state=42
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )

    # 5. ĐÁNH GIÁ CHÍNH XÁC
    y_pred_log = model.predict(X_test)
    y_test_log = y_test.values

    r2_log = r2_score(y_test_log, y_pred_log)
    
    y_pred_real = np.expm1(y_pred_log)
    y_test_real = np.expm1(y_test_log)

    r2_real = r2_score(y_test_real, y_pred_real)
    mae = mean_absolute_error(y_test_real, y_pred_real)
    rmse = np.sqrt(mean_squared_error(y_test_real, y_pred_real))

    print("=== ĐÁNH GIÁ ĐỘ CHÍNH XÁC MÔ HÌNH DÙNG LOG_AREA ===")
    print(f"📊 Hệ số R² Score (Log-scale): {r2_log:.4f}")
    print(f"📊 Hệ số R² Score (Thực tế): {r2_real:.4f} (Giải thích được {r2_real*100:.2f}% biến động giá)")
    print(f"📉 Sai số Tuyệt đối MAE: {mae:.2f} triệu VNĐ/m²")
    print(f"📉 Sai số RMSE: {rmse:.2f} triệu VNĐ/m²")

    explainer = shap.TreeExplainer(model)
    shap_values_test = explainer(X_test)

    return model, explainer, feature_cols, X_train, X_test, y_train, y_test, shap_values_test, df_clean

def save_trained_model(model):
    model.save_model(MODEL_PATH)
    print(f"✅ Đã lưu mô hình thành công vào file '{MODEL_PATH}'!")

def load_model_and_explainer(csv_path=data_path):
    if os.path.exists(MODEL_PATH):
        print(f"⚡ Đang load mô hình từ file có sẵn '{MODEL_PATH}'...")
        model = xgb.XGBRegressor()
        model.load_model(MODEL_PATH)
        explainer = shap.TreeExplainer(model)
        
        df = pd.read_csv(csv_path)
        ignore_cols = ['id', 'address', 'Ma_BDS', 'total_price_millions', 'price_per_m2_millions', 'area', 'Unnamed: 0']
        feature_cols = [c for c in df.columns if c not in ignore_cols]
        if 'log_area' not in feature_cols:
            feature_cols.append('log_area')
            
        return model, explainer, feature_cols
    else:
        print("⏳ Chưa thấy file model.json, đang tiến hành train mô hình mới...")
        model, explainer, feature_cols, _, _, _, _, _, _ = train_and_get_pipeline(csv_path)
        save_trained_model(model)
        return model, explainer, feature_cols

if __name__ == "__main__":
    model, explainer, feature_cols, _, X_test, _, _, shap_values_test, _ = train_and_get_pipeline()
    save_trained_model(model)
    print(f"🚀 Model Engine Cải tiến đã sẵn sàng! Số đặc trưng: {len(feature_cols)}")