import streamlit as st
import requests
import pandas as pd
import altair as alt

st.title("📈 股票分析系统")

ticker = st.text_input("输入股票代码（如 AAPL）", "AAPL")

if st.button("开始分析"):
    url = f"http://127.0.0.1:8000/api/stock?ticker={ticker}"
    data = requests.get(url).json()

    if "error" in data:
        st.error(data["error"])
    else:
        # -------------------------
        # 三列布局
        # -------------------------
        col1, col2, col3 = st.columns(3)

        # 基本信息
        with col1:
            st.subheader("📌 基本信息")
            change = data["change_percent"]
            color = "green" if change >= 0 else "red"

            st.markdown(f"### 当前价格：**{data['price']}**")
            st.markdown(f"### <span style='color:{color}'>涨跌幅：{change}%</span>", unsafe_allow_html=True)
            st.write(f"MA5：{data['ma5']}")
            st.write(f"MA20：{data['ma20']}")

        # 趋势图
        with col2:
            st.subheader("📉 过去 30 天趋势图")
            df_trend = pd.DataFrame(data["trend"])
            chart = (
                alt.Chart(df_trend)
                .mark_line()
                .encode(x="date:T", y="close:Q")
            )
            st.altair_chart(chart, use_container_width=True)

        # 估值分析
        with col3:
            st.subheader("💰 估值分析")
            st.write(f"PE：{data['valuation']['pe_ratio']}")
            st.write(f"PE 分位数：{data['valuation']['pe_percentile']}")
            st.write(f"DCF 合理股价：{round(data['valuation']['dcf_price'], 2)}")

            # 估值对比图
            st.subheader("📈 当前价格 vs DCF 合理股价")
            df_compare = pd.DataFrame({
                "项目": ["当前价格", "DCF 合理股价"],
                "数值": [data["price"], data["valuation"]["dcf_price"]]
            })

            chart_compare = (
                alt.Chart(df_compare)
                .mark_bar()
                .encode(
                    x="项目:N",
                    y="数值:Q",
                    color="项目:N",
                    tooltip=["项目", "数值"]
                )
            )
            st.altair_chart(chart_compare, use_container_width=True)

        # -------------------------
        # 财报表格
        # -------------------------
        st.subheader("📊 财报（收入、净利润、自由现金流）")

        fin = data["financials"]

        if len(fin["revenue"]) == 0 or len(fin["net_income"]) == 0 or len(fin["free_cash_flow"]) == 0:
            st.warning("财报数据不足，无法显示财报表格。")
        else:
            min_len = min(len(fin["revenue"]), len(fin["net_income"]), len(fin["free_cash_flow"]))

            # 单位转换：全部换成 Billion（十亿）
            def to_billion(lst):
                return [round(x / 1_000_000_000, 2) for x in lst]

            rev = to_billion(fin["revenue"][:min_len])
            ni = to_billion(fin["net_income"][:min_len])
            fcf = to_billion(fin["free_cash_flow"][:min_len])

            df_fin = pd.DataFrame({
                "Revenue": rev,
                "Net Income": ni,
                "Free Cash Flow": fcf
            })

            df_fin = df_fin.T
            df_fin.columns = [f"Year {i+1}" for i in range(df_fin.shape[1])]

            st.dataframe(df_fin)

            st.dataframe(df_fin)