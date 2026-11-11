import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
# Import hàm load mô hình có sẵn và pipeline từ model.py
from model import load_model_and_explainer, train_and_get_pipeline

print("⏳ Đang nạp mô hình & dữ liệu...")

# 1. NẠP MÔ HÌNH VÀ DỮ LIỆU ĐÃ HUẤN LUYỆN (ƯU TIÊN LOAD FILE JSON)
# Sử dụng train_and_get_pipeline để lấy đúng tập Test đại diện cho báo cáo
model, explainer, feature_cols, X_train, X_test, y_train, y_test, shap_values_test, df_clean = train_and_get_pipeline()

# Thử nạp mô hình đã lưu từ file xgb_model.json (nếu có) để dự đoán nhanh
try:
    loaded_model, loaded_explainer, _ = load_model_and_explainer()
    model = loaded_model
    explainer = loaded_explainer
    print("⚡ Đã nạp thành công mô hình pre-trained từ 'xgb_model.json'!")
except Exception as e:
    print(f"⚠️ Chưa thấy file lưu sẵn, sử dụng pipeline trực tiếp: {e}")

# ==============================================================================
# BIỂU ĐỒ 1: BIỂU ĐỒ TẦM QUAN TRỌNG CÁC ĐẶC TRƯNG TOÀN CỤC (GLOBAL SHAP)
# ==============================================================================
mean_shap = np.abs(shap_values_test.values).mean(axis=0)
df_importance = pd.DataFrame({
    'Feature': X_test.columns,
    'SHAP_Importance': mean_shap
}).sort_values(by='SHAP_Importance', ascending=True)

# Phân loại nhóm thuộc tính để tô màu Plotly
df_importance['Category'] = df_importance['Feature'].apply(
    lambda x: 'Thuộc tính Nội tại' if x in ['area', 'log_area', 'bedrooms', 'bathrooms', 'floors', 'property_type'] 
    else ('Khoảng cách Tiện ích' if x.startswith('dist_') else 'Mật độ Tiện ích (1-2km)')
)

fig_global = px.bar(
    df_importance,
    x='SHAP_Importance',
    y='Feature',
    color='Category',
    orientation='h',
    title='<b>1. Tầm quan trọng Toàn cục của các Tiện ích Ngoại tại & Thuộc tính BĐS (Global SHAP)</b>',
    labels={'SHAP_Importance': 'Mức độ đóng góp trung bình (log-scale SHAP)', 'Feature': 'Thuộc tính'},
    color_discrete_map={
        'Thuộc tính Nội tại': '#636EFA',
        'Khoảng cách Tiện ích': '#EF553B',
        'Mật độ Tiện ích (1-2km)': '#00CC96'
    }
)
fig_global.update_layout(template='plotly_white', height=700, font=dict(family="Arial", size=12))

# ==============================================================================
# BIỂU ĐỒ 2: THÁC NƯỚC ĐỊNH GIÁ CHO 1 CĂN NHÀ MẪU TRONG TẬP TEST (SHAP WATERFALL)
# ==============================================================================
sample_idx = 0
base_price = np.expm1(shap_values_test.base_values[sample_idx])
actual_price = np.expm1(y_test.iloc[sample_idx])

shap_sample = shap_values_test.values[sample_idx]

df_sample_shap = pd.DataFrame({
    'Feature': X_test.columns,
    'SHAP_val': shap_sample,
    'Feature_Val': X_test.iloc[sample_idx].values
}).sort_values(by='SHAP_val', key=np.abs, ascending=False).head(8)

df_sample_shap['Contribution_Million_VND'] = df_sample_shap['SHAP_val'] * base_price

# Nhãn X kết hợp Tên đặc trưng + Giá trị thực tế (37m, 3 tiện ích...)
x_custom_labels = ["Giá trung bình TP"]
for _, row in df_sample_shap.iterrows():
    f_name, f_val = row['Feature'], row['Feature_Val']
    val_str = f"{f_val:.0f}m" if f_name.startswith('dist_') else (
        f"{int(f_val)} tiện ích" if f_name.startswith('count_') else (
            f"{f_val:.1f} m²" if f_name in ['area', 'log_area'] else str(f_val)
        )
    )
    x_custom_labels.append(f"<b>{f_name}</b><br><i>({val_str})</i>")
x_custom_labels.append("Giá dự đoán cuối")

fig_waterfall = go.Figure(go.Waterfall(
    name="Định giá BĐS",
    orientation="v",
    measure=["absolute"] + ["relative"] * len(df_sample_shap) + ["total"],
    x=x_custom_labels,
    textposition="outside",
    text=[f"{base_price:.1f}M"] + [f"{val:+.1f}M" for val in df_sample_shap['Contribution_Million_VND']] + [f"{actual_price:.1f}M"],
    y=[base_price] + df_sample_shap['Contribution_Million_VND'].tolist() + [0],
    connector={"line": {"color": "rgb(63, 63, 63)"}},
    decreasing={"marker": {"color": "#EF553B"}},
    increasing={"marker": {"color": "#00CC96"}},
    totals={"marker": {"color": "#636EFA"}}
))

sample_addr = df_clean.loc[X_test.index[sample_idx], 'address'] if 'address' in df_clean.columns else f"Căn số #{sample_idx+1}"
fig_waterfall.update_layout(
    title=f"<b>2. Phân rã Định giá Chi tiết Căn nhà Mẫu tại {str(sample_addr)[:45]}...</b>",
    yaxis_title="Đơn giá (Triệu VNĐ / m²)",
    xaxis_title="Thuộc tính & Giá trị thực tế",
    template="plotly_white",
    height=550
)

# ==============================================================================
# GỘP 2 BIỂU ĐỒ VÀO 1 TRANG HTML DUY NHẤT
# ==============================================================================
html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <title>Báo cáo Phân tích Tác động Tiện ích BĐS TP.HCM</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 30px; background-color: #f8f9fa; }}
        .header {{ text-align: center; margin-bottom: 30px; }}
        .card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 30px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 BÁO CÁO PHÂN TÍCH TIỆN ÍCH NGOẠI TẠI & ĐỊNH GIÁ BĐS TP.HCM</h1>
        <p>Kiến trúc tích hợp XGBoost Pre-trained + SHAP + Plotly Interactive</p>
    </div>
    <div class="card">{fig_global.to_html(full_html=False, include_plotlyjs='cdn')}</div>
    <div class="card">{fig_waterfall.to_html(full_html=False, include_plotlyjs=False)}</div>
</body>
</html>
"""

with open("dashboard_report.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("✅ Đã xuất file HTML gộp 2 biểu đồ thành công: 'dashboard_report.html'")