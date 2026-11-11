import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from model import load_model_and_explainer

st.set_page_config(page_title="Hệ thống Giải thích Định giá BĐS", layout="wide")

st.title("🏠 Hệ thống Định giá & Giải thích Thác nước BĐS cho Khách hàng")
st.markdown("Tải file `.csv` dữ liệu căn nhà cần định giá để nhận **Dự đoán Đơn giá** và **Biểu đồ Thác nước (SHAP Waterfall)** cho từng căn cụ thể.")

# 1. Import Engine từ model.py (Dùng cache)
@st.cache_resource
def get_engine():
    return load_model_and_explainer()

model, explainer, feature_cols = get_engine()

# Lấy danh sách cột đặc trưng chính xác từ mô hình XGBoost
expected_features = model.get_booster().feature_names

# 2. Upload file CSV từ khách hàng
uploaded_file = st.file_uploader("📂 Tải lên file CSV chứa danh sách BĐS cần dự đoán", type=["csv"])

if uploaded_file is not None:
    df_user = pd.read_csv(uploaded_file)
    
    # Loại bỏ Unnamed: 0 nếu file upload có chứa
    if 'Unnamed: 0' in df_user.columns:
        df_user = df_user.drop(columns=['Unnamed: 0'])

    st.success(f"✅ Đã tải thành công file chứa {len(df_user)} căn nhà!")
    
    # 3. TIỀN XỬ LÝ DỮ LIỆU INPUT
    df_clean_user = df_user.copy()

    # Bổ sung cột log_area từ cột area trong file input
    if 'area' in df_clean_user.columns and 'log_area' not in df_clean_user.columns:
        df_clean_user['log_area'] = np.log1p(df_clean_user['area'])

    # Điền giá trị missing cho tiện ích
    count_cols = [c for c in df_clean_user.columns if c.startswith('count_')]
    dist_cols = [c for c in df_clean_user.columns if c.startswith('dist_')]
    df_clean_user[count_cols] = df_clean_user[count_cols].fillna(0)
    df_clean_user[dist_cols] = df_clean_user[dist_cols].fillna(10000.0)

    # ĐẢM BẢO X_USER XÂY DỰNG ĐÚNG 100% CẢ TÊN VÀ THỨ TỰ CỘT THEO EXPECTED_FEATURES
    X_user = pd.DataFrame()
    for col in expected_features:
        if col in df_clean_user.columns:
            X_user[col] = df_clean_user[col]
        else:
            X_user[col] = 0.0

    # Ép kiểu dữ liệu chuẩn cho XGBoost
    for col in X_user.columns:
        if col in ['property_type', 'district', 'Quan_Huyen'] or X_user[col].dtype == 'object':
            X_user[col] = X_user[col].astype('category')
        else:
            X_user[col] = pd.to_numeric(X_user[col], errors='coerce')

    # 4. Dự đoán Đơn giá m²
    preds_log = model.predict(X_user)
    preds_price = np.expm1(preds_log)
    df_user['Giá Dự Đoán (Triệu VNĐ/m²)'] = np.round(preds_price, 2)

    # Hiển thị bảng kết quả
    st.subheader("📋 1. Bảng Dự đoán Đơn giá BĐS")
    display_cols = [c for c in ['address', 'property_type', 'area', 'Giá Dự Đoán (Triệu VNĐ/m²)'] if c in df_user.columns]
    st.dataframe(df_user[display_cols], use_container_width=True)

    # 5. SHAP Waterfall
    shap_user = explainer(X_user)

    st.markdown("---")
    st.subheader("🎯 2. Giải thích Chi tiết Thác nước (SHAP Waterfall) cho 1 Căn nhà Cụ thể")

    selected_idx = st.selectbox(
        "Chọn căn nhà bạn muốn xem phân rã định giá:",
        options=list(range(len(df_user))),
        format_func=lambda i: f"Căn #{i+1}: {df_user['address'].iloc[i] if 'address' in df_user.columns else f'BĐS vị trí {i+1}'} ({df_user['Giá Dự Đoán (Triệu VNĐ/m²)'].iloc[i]} Triệu/m²)"
    )

    base_price = np.expm1(shap_user.base_values[selected_idx])
    pred_val = preds_price[selected_idx]
    
    shap_single = shap_user.values[selected_idx]
    
    df_single_shap = pd.DataFrame({
        'Feature': X_user.columns,
        'SHAP_val': shap_single,
        'Feature_Val': X_user.iloc[selected_idx].values
    }).sort_values(by='SHAP_val', key=np.abs, ascending=False).head(8)

    df_single_shap['Contribution_Million_VND'] = df_single_shap['SHAP_val'] * base_price

    x_labels = ["Giá trung bình TP"]
    for _, row in df_single_shap.iterrows():
        f_name, f_val = row['Feature'], row['Feature_Val']
        val_str = f"{f_val:.0f}m" if f_name.startswith('dist_') else (
            f"{int(f_val)} tiện ích" if f_name.startswith('count_') else (
                f"{f_val:.1f} m²" if f_name in ['area', 'log_area'] else str(f_val)
            )
        )
        x_labels.append(f"<b>{f_name}</b><br><i>({val_str})</i>")
    x_labels.append("Giá dự đoán")

    fig_waterfall_user = go.Figure(go.Waterfall(
        name="Định giá BĐS",
        orientation="v",
        measure=["absolute"] + ["relative"] * len(df_single_shap) + ["total"],
        x=x_labels,
        textposition="outside",
        text=[f"{base_price:.1f}M"] + [f"{val:+.1f}M" for val in df_single_shap['Contribution_Million_VND']] + [f"{pred_val:.1f}M"],
        y=[base_price] + df_single_shap['Contribution_Million_VND'].tolist() + [0],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        decreasing={"marker": {"color": "#EF553B"}},
        increasing={"marker": {"color": "#00CC96"}},
        totals={"marker": {"color": "#636EFA"}}
    ))

    addr_title = df_user['address'].iloc[selected_idx] if 'address' in df_user.columns else f"Căn số {selected_idx+1}"
    fig_waterfall_user.update_layout(
        title=f"<b>Phân rã Định giá Thác nước cho căn: {addr_title}</b>",
        yaxis_title="Đơn giá (Triệu VNĐ / m²)",
        xaxis_title="Thuộc tính & Giá trị thực tế của Căn nhà này",
        template="plotly_white",
        height=550
    )

    st.plotly_chart(fig_waterfall_user, use_container_width=True)

else:
    st.info("💡 Vui lòng tải lên file CSV để hệ thống tự động dự đoán giá và xuất biểu đồ Thác nước (Waterfall Chart) cho từng căn nhà.")