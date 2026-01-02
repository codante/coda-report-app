import streamlit as st
import pandas as pd
import plotly.express as px

# 页面配置
st.set_page_config(page_title="报表台", layout="wide")

# 初始化 session state
if 'df' not in st.session_state:
    st.session_state.df = None

# ===== 左侧 Sidebar =====
with st.sidebar:
    st.header("📁 文件上传")
    uploaded_file = st.file_uploader(
        "选择 CSV 或 Excel 文件",
        type=['csv', 'xlsx'],
        help="支持 .csv 和 .xlsx 格式"
    )
    
    if uploaded_file is not None:
        if uploaded_file.size > 100 * 1024 * 1024:
            st.error("文件过大，请上传小于 100MB 的文件")
            st.stop()                
        try:
            # 根据文件类型读取
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            # 检查是否为空
            if df.empty:
                st.error("⚠️ 文件为空，请上传包含数据的文件")
                st.session_state.df = None
            else:
                st.session_state.df = df
                st.success(f"✅ 成功读取 {len(df)} 行数据")
                
        except Exception as e:
            st.error(f"❌ 文件读取失败: {str(e)}")
            st.session_state.df = None

# ===== 主体 Main Area =====
st.title("📊 报表台")

df = st.session_state.df

if df is None:
    st.info("👆 请在左侧上传 CSV 或 Excel 文件开始使用")
else:
    # 插入以下代码（在第 48 行后，第 49 行前）
    # 查找数值列（只查找一次）
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    
    # === 数据总览卡片区 ===  # 原来的第 49 行
    st.subheader("📈 数据总览")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("总记录数", len(df))
    
    with col2:
        st.metric("总列数", len(df.columns))
    
    with col3:
        if numeric_cols:
            avg_value = df[numeric_cols[0]].mean()
            if pd.isna(avg_value):
                st.metric("数值列平均值", "N/A")
            else:
                st.metric(f"{numeric_cols[0]} 平均值", f"{avg_value:.2f}")
        else:
            st.metric("数值列平均值", "N/A")
    
    st.divider()
    
    # 插入以下代码（在第 68 行后，第 70 行前）
    # 如果平均值为 NaN，跳过图表和导出区域
    if numeric_cols and df[numeric_cols[0]].dropna().empty:
        st.warning("⚠️ 数值列全为空，无法绘制趋势图")
    elif not numeric_cols:
        st.warning("⚠️ 未找到数值列，无法绘制趋势图")
    else:
        # === 趋势图 ===  # 原来的第 70 行
        st.subheader("📉 趋势图")
    
    # 查找日期列
    date_col = None
    for col in df.columns:
        try:
            pd.to_datetime(df[col], errors='raise')
            date_col = col
            break
        except:
            continue
    
    
    else:
        try:
            # 准备数据
            plot_df = df.copy()
            
            # 设置 X 轴
            if date_col:
                plot_df[date_col] = pd.to_datetime(plot_df[date_col])
                x_col = date_col
            else:
                plot_df['行号'] = range(len(plot_df))
                x_col = '行号'
            
            # Y 轴使用第一个数值列
            y_col = numeric_cols[0]
            
            # 绘制图表
            fig = px.line(
                plot_df,
                x=x_col,
                y=y_col,
                title=f"{y_col} 趋势图",
                labels={x_col: x_col, y_col: y_col}
            )
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"⚠️ 绘图失败: {str(e)}")
        

# ===== 底部导出按钮 =====
st.divider()
col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 4])

with col_btn1:
    if st.button("📥 导出报表", type="primary", use_container_width=True):
        st.info("🚧 TODO: 导出功能开发中...")


