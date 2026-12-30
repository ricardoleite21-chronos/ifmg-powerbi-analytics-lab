# IFMG Power BI Analytics Lab
[English](README.md)

Projeto de portfólio baseado no curso de Formação Continuada **Análise e Visualização de Dados com Power BI**, do IFMG, com carga horária de 40 horas e conclusão em 30/12/2026.

O projeto consolida três casos de Business Intelligence: classificação geográfica, checagem de fatos e desempenho financeiro. As bases são independentes e não possuem relacionamento artificial entre si.

## Entregas
- Projeto Power BI (PBIP) com três páginas e medidas DAX.
- Consultas Power Query com dados agregados incorporados, sem caminhos absolutos.
- Scripts para preparar dados a partir dos arquivos originais autorizados e gerar o PBIP.
- 18 testes locais de qualidade e integridade.
- [Prévia dos gráficos](assets/financial-preview.png), [documentação](docs/COURSE_MAP.md) e [certificado público protegido](certificates/IFMG_PowerBI_Public_Copy.pdf).

## Indicadores
- 249 registros geográficos com código de sub-região.
- 4.921 checagens de fatos; 996 com link de vídeo preenchido.
- 607 registros financeiros após exclusão do produto Montana; vendas de US$ 103.335.548,38, lucro de US$ 14.778.947,38 e margem de 14,30%.

## Executar
Extraia os arquivos e abra `powerbi/IFMG_Analytics.pbip` no Power BI Desktop atualizado. Clique Atualizar. O mapa Azure Maps pode depender de conexão e configuração de segurança. A exportação para PBIX deve ser feita pelo Desktop.

```bash
python src/validate.py
python -m unittest discover -s tests -v
```

Os testes passaram localmente. Renderização, atualização efetiva e exportação nativa no Power BI Desktop ainda não foram validadas. O projeto não foi publicado no Power BI Service ou GitHub, e o fluxo de integração contínua somente será executado após o primeiro push.
