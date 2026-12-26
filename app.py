from datetime import date
from decimal import Decimal
import pandas as pd
import streamlit as st

from driverprofit.database import init_db
from driverprofit.repository import (
    get_settings, save_settings, save_daily_record, get_daily_records,
    get_month_records, get_record_by_date, delete_record
)
from driverprofit.calculations import calculate_day, month_summary, classify_day

st.set_page_config(page_title="DriverProfit", page_icon="🚗", layout="wide")
init_db()

st.title("DriverProfit")
st.caption("Controle de produtividade e rentabilidade para motorista de aplicativo")

settings = get_settings()

with st.sidebar:
    st.header("Configurações")
    st.write("Valores iniciais do projeto")
    with st.form("settings_form"):
        rent = st.number_input("Aluguel diário (R$)", min_value=0.0, value=float(settings["daily_rent"]), step=5.0)
        goal = st.number_input("Meta de lucro por dia trabalhado (R$)", min_value=0.0, value=float(settings["daily_goal"]), step=10.0)
        efficiency = st.number_input("Consumo médio do veículo (km/l)", min_value=0.1, value=float(settings["km_per_liter"]), step=0.5)
        fuel_price = st.number_input("Preço de referência do combustível (R$/litro)", min_value=0.0, value=float(settings["fuel_price"]), step=0.10)
        if st.form_submit_button("Salvar configurações"):
            save_settings(rent, goal, efficiency, fuel_price)
            st.success("Configurações salvas.")
            st.rerun()
    st.caption("O preço e o consumo podem ser ajustados em cada lançamento diário.")

tab1, tab2, tab3 = st.tabs(["Visão mensal", "Lançamento diário", "Histórico"])

today = date.today()
with tab1:
    col_month, _ = st.columns([1, 3])
    with col_month:
        selected_month = st.date_input("Mês de referência", value=today.replace(day=1))
    records = get_month_records(selected_month.year, selected_month.month)
    summary = month_summary(
        records, selected_month.year, selected_month.month, today,
        Decimal(str(settings["daily_rent"])), Decimal(str(settings["daily_goal"]))
    )
    st.subheader(selected_month.strftime("%B/%Y"))
    cols = st.columns(4)
    cols[0].metric("Faturamento", f"R$ {summary['revenue']:.2f}")
    cols[1].metric("Combustível consumido", f"R$ {summary['fuel_cost']:.2f}")
    cols[2].metric("Aluguel provisionado", f"R$ {summary['rent_cost']:.2f}")
    cols[3].metric("Lucro líquido", f"R$ {summary['net_profit']:.2f}",
                   delta=f"Meta acumulada: R$ {summary['goal_total']:.2f}")
    cols2 = st.columns(4)
    cols2[0].metric("KM rodados", f"{summary['km']:.1f} km")
    cols2[1].metric("Dias trabalhados", str(summary["worked_days"]))
    cols2[2].metric("Dias produtivos", str(summary["productive_days"]))
    cols2[3].metric("Meta restante", f"R$ {max(Decimal('0'), summary['goal_total'] - summary['net_profit']):.2f}")

    st.info(
        f"Projeção de aluguel para o mês completo: R$ {summary['full_month_rent']:.2f}. "
        f"A meta acumulada considera somente {summary['worked_days']} dia(s) trabalhado(s)."
    )
    if records:
        df = pd.DataFrame([{
            "Data": r["work_date"], "Faturamento (R$)": float(r["revenue"]),
            "KM": float(r["km_driven"]), "Combustível (R$)": float(r["fuel_cost"]),
            "Aluguel (R$)": float(settings["daily_rent"]),
            "Outras despesas (R$)": float(r["other_expenses"]),
            "Lucro líquido (R$)": float(r["net_profit"]),
            "Status": r["status"]
        } for r in records])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Exportar mês em CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"driverprofit_{selected_month:%Y_%m}.csv", mime="text/csv")
    else:
        st.warning("Ainda não existem lançamentos para este mês.")

with tab2:
    st.subheader("Registrar ou atualizar um dia")
    st.caption("O custo do aluguel diário é aplicado automaticamente, mesmo em dias sem trabalho.")
    with st.form("daily_form"):
        work_date = st.date_input("Data do trabalho", value=today)
        existing = get_record_by_date(work_date.isoformat())
        c1, c2, c3 = st.columns(3)
        with c1:
            km_start = st.number_input("KM inicial", min_value=0.0, value=float(existing["km_start"]) if existing else 0.0, step=1.0)
            km_end = st.number_input("KM final", min_value=0.0, value=float(existing["km_end"]) if existing else 0.0, step=1.0)
        with c2:
            revenue = st.number_input("Faturamento bruto Uber (R$)", min_value=0.0, value=float(existing["revenue"]) if existing else 0.0, step=10.0)
            hours = st.number_input("Horas trabalhadas", min_value=0.0, value=float(existing["hours"]) if existing else 0.0, step=0.5)
        with c3:
            km_liter = st.number_input("Consumo médio (km/l)", min_value=0.1, value=float(existing["km_per_liter"]) if existing else float(settings["km_per_liter"]), step=0.5)
            price_liter = st.number_input("Preço do combustível (R$/litro)", min_value=0.0, value=float(existing["fuel_price"]) if existing else float(settings["fuel_price"]), step=0.10)
        rides = st.number_input("Quantidade de corridas", min_value=0, value=int(existing["rides"]) if existing else 0, step=1)
        other = st.number_input("Outras despesas do dia (R$)", min_value=0.0, value=float(existing["other_expenses"]) if existing else 0.0, step=5.0)
        notes = st.text_area("Observações", value=existing["notes"] if existing else "")
        submitted = st.form_submit_button("Salvar lançamento", type="primary")
        if submitted:
            if km_end < km_start:
                st.error("O KM final não pode ser menor que o KM inicial.")
            else:
                payload = {
                    "work_date": work_date.isoformat(), "km_start": km_start, "km_end": km_end,
                    "revenue": revenue, "hours": hours, "rides": rides,
                    "km_per_liter": km_liter, "fuel_price": price_liter,
                    "other_expenses": other, "notes": notes
                }
                result = calculate_day(payload, Decimal(str(settings["daily_rent"])), Decimal(str(settings["daily_goal"])))
                save_daily_record(payload, result)
                st.success(f"Registro salvo. Lucro líquido estimado: R$ {result['net_profit']:.2f} — {result['status']}")
                st.rerun()

with tab3:
    st.subheader("Gerenciar histórico")
    all_records = get_daily_records()
    if all_records:
        for r in all_records:
            with st.expander(f"{r['work_date']} — R$ {float(r['net_profit']):.2f} — {r['status']}"):
                st.write(f"Faturamento: R$ {float(r['revenue']):.2f} | KM: {float(r['km_driven']):.1f} | Combustível: R$ {float(r['fuel_cost']):.2f}")
                st.write(r["notes"] or "Sem observações.")
                if st.button("Excluir lançamento", key=f"del_{r['work_date']}"):
                    delete_record(r["work_date"])
                    st.rerun()
    else:
        st.info("Nenhum registro cadastrado.")
