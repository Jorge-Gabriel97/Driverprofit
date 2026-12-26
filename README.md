# DriverProfit

MVP em Python + Streamlit + SQLite para acompanhar faturamento, quilometragem, consumo estimado de combustível e resultado líquido de motorista de aplicativo.

## Regras iniciais

- Aluguel do veículo: R$ 50,00 por dia corrido, inclusive dias sem trabalho.
- Meta: R$ 150,00 de lucro líquido por dia trabalhado.
- Combustível: estimado por `km rodados / km por litro * preço por litro`.
- O lançamento diário guarda o preço e a eficiência usados naquele dia para preservar o histórico.
- O mês atual provisiona aluguel até a data de hoje. Meses anteriores consideram todos os dias do mês.
- A meta mensal acumulada considera somente os dias que possuem lançamento de trabalho.
- O combustível comprado não é tratado como combustível consumido. O app estima o consumo pela distância e eficiência informadas.

## Pré-requisitos

- Python 3.12 ou superior
- pip

## Instalação

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Linux/macOS:
```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

O banco `driverprofit.db` será criado automaticamente na primeira execução.

## Testes

```bash
pytest
```

## Observações importantes

1. Configure o consumo médio real do veículo e o preço do combustível antes de usar os resultados para tomada de decisão.
2. O resultado é uma estimativa operacional, não uma apuração contábil. Inclua despesas adicionais quando existirem.
3. O aluguel é provisionado por dia corrido. O pagamento efetivo pode ocorrer em outra data; o app acompanha o custo econômico diário.
4. O MVP não integra diretamente com a Uber nem importa automaticamente corridas.
5. Faça backup periódico do arquivo `driverprofit.db`.
