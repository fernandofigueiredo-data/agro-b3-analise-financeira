// Apresentação de portfólio do projeto Agro DRE, no design system Safra.
// Estrutura do modelo nestle-master-data-audit.pptx: capa, contexto, perguntas Q1–Q4, insight, implicações e ação.
//
// Como gerar (de dentro de apresentacao/):
//   npm install pptxgenjs react-icons react react-dom sharp
//   SKILL_DIR=<pasta da skill pptx, que tem scripts/apply_theme.js> node gerar.js agro-dre-cvm.pptx
//   uv run --with openpyxl --with defusedxml python planilhas.py agro-dre-cvm.pptx
// O segundo passo é obrigatório: sem ele os gráficos saem em branco na pré-visualização do Mac.
const pptxgen = require("pptxgenjs");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.SKILL_DIR + "/scripts/apply_theme.js");

const SAIDA = process.argv[2];

// ---- Safra: tokens ----------------------------------------------------------
const T = {
  papel: "FAF9F5", cartao: "FFFFFF", palha: "F3F1EA", borda: "E4E1D6", grade: "ECEAE2",
  tinta: "1F2A22", tinta2: "56605A", tinta3: "8A918A", mata: "1E4D36",
  lavoura: "2E7D4F", irrigacao: "2E6DB4", ipe: "D0648C", soja: "C48A0E", uva: "7B5EA7", terra: "B4482B",
  sojaClara: "D9A43C", lavouraClara: "4F8F6A",
};
const THEME = {
  name: "Safra · Agro DRE", headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: T.tinta, lt1: T.cartao, dk2: T.mata, lt2: T.papel,
    accent1: T.lavoura, accent2: T.irrigacao, accent3: T.ipe, accent4: T.soja, accent5: T.uva, accent6: T.terra,
    hlink: T.irrigacao, folHlink: T.uva },
};

const br = (v, d = 1) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(d).replace(".", ",");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,333 × 7,5 pol, como o modelo
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Quem segurou margem no agro listado depois do boom?";
pres.author = "Fernando Figueiredo";
const C = pres.SchemeColor;

const W = 13.333, M = 0.5;
const RODAPE = "Agro DRE · CVM  |  Dados até jun/2026  |  Projeto independente, sem vínculo com as empresas";

// ---- Layouts ----------------------------------------------------------------
pres.defineSlideMaster({
  title: "CAPA", background: { color: T.mata },
  objects: [],
});
pres.defineSlideMaster({
  title: "CONTEUDO", background: { color: T.papel },
  objects: [
    { placeholder: { options: { name: "titulo", type: "title", x: M, y: 0.42, w: 7.6, h: 0.62, fontSize: 30, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "subtitulo", type: "body", x: M, y: 1.1, w: W - 2 * M, h: 0.4, fontSize: 16, italic: true, color: T.tinta2, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: RODAPE, options: { x: M, y: 7.06, w: 10.5, h: 0.25, fontSize: 9, color: T.tinta2, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.5, y: 7.06, w: 0.5, h: 0.25, fontSize: 9, color: T.tinta2, align: "right" },
});
pres.defineSlideMaster({
  title: "ESCURO", background: { color: T.mata },
  objects: [
    { placeholder: { options: { name: "titulo", type: "title", x: M, y: 0.42, w: 7.6, h: 0.62, fontSize: 30, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "subtitulo", type: "body", x: M, y: 1.1, w: W - 2 * M, h: 0.4, fontSize: 16, italic: true, color: T.palha, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: RODAPE, options: { x: M, y: 7.06, w: 10.5, h: 0.25, fontSize: 9, color: T.palha, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.5, y: 7.06, w: 0.5, h: 0.25, fontSize: 9, color: T.palha, align: "right" },
});

// ---- Peças ------------------------------------------------------------------
async function icone(Comp, cor = "#FFFFFF") {
  const svg = renderToStaticMarkup(React.createElement(Comp, { size: 256, color: cor }));
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}
function cartao(s, x, y, w, h, nome, cor = T.cartao, borda = T.borda) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: cor },
    line: { color: borda, width: 0.75 }, objectName: nome });
}
function rotulo(s, texto, x, y, w, cor = T.lavoura) {
  s.addText(texto.toUpperCase(), { x, y, w, h: 0.3, fontSize: 11, bold: true, color: cor, charSpacing: 2, margin: 0, isTextBox: true });
}
const ETAPAS = ["Contexto", "Dados", "Insight", "Implicações", "Ação"];
function progresso(s, atual, escuro = false) {
  const x0 = 8.75, passo = 0.98, d = 0.34, y = 0.42;
  ETAPAS.forEach((nome, i) => {
    const n = i + 1, cx = x0 + i * passo;
    const feito = n < atual, agora = n === atual;
    const fill = agora ? T.soja : feito ? (escuro ? T.lavoura : T.mata) : (escuro ? T.mata : T.cartao);
    const linha = agora || feito ? fill : (escuro ? T.palha : T.borda);
    const corNum = agora ? T.tinta : feito ? T.cartao : (escuro ? T.palha : T.tinta2);
    s.addShape(pres.shapes.OVAL, { x: cx, y, w: d, h: d, fill: { color: fill }, line: { color: linha, width: 1 }, objectName: `Etapa ${n}` });
    s.addText(String(n), { x: cx, y, w: d, h: d, fontSize: 11, bold: true, color: corNum, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(nome, { x: cx - 0.33, y: y + d + 0.06, w: d + 0.66, h: 0.22, fontSize: 9, bold: agora,
      color: escuro ? T.palha : (agora ? T.tinta : T.tinta2), align: "center", margin: 0, isTextBox: true });
  });
}
function numero(s, valor, texto, x, y, w, tam = 48, cor = T.mata) {
  s.addText(valor, { x, y, w, h: tam / 72 * 1.25, fontSize: tam, bold: true, color: cor, margin: 0, valign: "top", isTextBox: true });
  s.addText(texto, { x, y: y + tam / 72 * 1.3, w, h: 0.9, fontSize: 13, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
}
function apoio(s, valor, texto, x, y, w) {
  s.addText(valor, { x, y, w, h: 0.42, fontSize: 24, bold: true, color: T.mata, margin: 0, valign: "top", isTextBox: true });
  s.addText(texto, { x, y: y + 0.42, w, h: 0.5, fontSize: 12, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
}
function fonte(s, texto, x, y, w) {
  s.addText(texto, { x, y, w, h: 0.4, fontSize: 9, color: T.tinta2, margin: 0, valign: "top", isTextBox: true });
}
// Estilo único de gráfico (mesma fonte, cor e tamanho em todos)
const EIXO = { catAxisLabelColor: T.tinta2, valAxisLabelColor: T.tinta2, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", valGridLine: { color: T.grade, size: 0.75 },
  catGridLine: { style: "none" }, catAxisLineShow: false, valAxisLineShow: false, catAxisLabelPos: "low",
  dataLabelColor: T.tinta, dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt",
  legendFontFace: "+mn-lt", legendFontSize: 10, legendColor: T.tinta2,
  titleFontFace: "+mn-lt", titleFontSize: 12, titleColor: T.tinta, showTitle: true };

// Painel de pergunta: gráfico à esquerda, destaque e apoio à direita (slides Q)
function slidePergunta(s, { grafico, fonteTxt, destaque, apoios }) {
  cartao(s, M, 1.7, 8.2, 5.15, "Cartão do gráfico");
  grafico(s, M + 0.2, 1.85, 7.8, 4.35);
  fonte(s, fonteTxt, M + 0.25, 6.3, 7.7);
  const xd = 8.95, wd = W - M - xd;
  cartao(s, xd, 1.7, wd, 2.5, "Cartão de destaque");
  rotulo(s, "Destaque principal", xd + 0.25, 1.88, wd - 0.5);
  numero(s, destaque[0], destaque[1], xd + 0.25, 2.25, wd - 0.5);
  cartao(s, xd, 4.35, wd, 2.5, "Cartão de apoio");
  rotulo(s, "Dado de suporte", xd + 0.25, 4.53, wd - 0.5);
  apoio(s, apoios[0][0], apoios[0][1], xd + 0.25, 4.9, wd - 0.5);
  apoio(s, apoios[1][0], apoios[1][1], xd + 0.25, 5.85, wd - 0.5);
}

(async () => {
  const I = {
    pergunta: await icone(fa.FaQuestion), negocio: await icone(fa.FaBriefcase), risco: await icone(fa.FaExclamationTriangle),
    acao: await icone(fa.FaCheck), cvm: await icone(fa.FaDatabase), python: await icone(fa.FaCode),
    modelo: await icone(fa.FaCubes), painel: await icone(fa.FaChartBar), seta: await icone(fa.FaArrowRight, "#" + T.tinta3),
  };

  // 1. Capa --------------------------------------------------------------------
  pres.addSection({ title: "Abertura" });
  let s = pres.addSlide({ masterName: "CAPA", sectionTitle: "Abertura" });
  s.addText("PORTFÓLIO · BI E FP&A", { x: 0.75, y: 1.35, w: 7, h: 0.3, fontSize: 12, bold: true, color: T.sojaClara, charSpacing: 3, margin: 0, isTextBox: true });
  s.addText("Quem segurou margem no agro listado depois do boom?", { x: 0.75, y: 1.8, w: 6.9, h: 2.4, fontSize: 40, bold: true, color: T.cartao, margin: 0, valign: "top", isTextBox: true });
  s.addText("DRE de 12 empresas do agro, de 2019 a 2026, com dados públicos da CVM, um modelo Power BI de 61 medidas e um simulador de preço e custo",
    { x: 0.75, y: 4.3, w: 6.6, h: 1.0, fontSize: 18, color: T.palha, margin: 0, valign: "top", isTextBox: true });
  s.addText("Fernando Figueiredo  |  Dados até jun/2026  |  Projeto independente", { x: 0.75, y: 6.35, w: 7, h: 0.3, fontSize: 12, color: T.palha, margin: 0, isTextBox: true });
  // Motivo: a mediana real da margem líquida, com os anos do boom em ouro
  const med = [["2020", 11.9], ["2021", 12.6], ["2022", 12.3], ["2023", 8.3], ["2024", 6.0], ["2025", 4.9], ["jun/26", 3.9]];
  const bx = 8.35, bw = 0.5, gap = 0.17, base = 5.75, escala = 0.27;
  med.forEach(([ano, v], i) => {
    const h = v * escala, x = bx + i * (bw + gap), boom = ano === "2021" || ano === "2022";
    s.addShape(pres.shapes.RECTANGLE, { x, y: base - h, w: bw, h, fill: { color: boom ? T.soja : T.lavouraClara }, line: { type: "none" }, objectName: `Barra ${ano}` });
    s.addText(v.toFixed(1).replace(".", ","), { x: x - 0.1, y: base - h - 0.3, w: bw + 0.2, h: 0.26, fontSize: 11, bold: boom, color: T.cartao, align: "center", margin: 0, isTextBox: true });
    s.addText(ano, { x: x - 0.12, y: base + 0.06, w: bw + 0.24, h: 0.24, fontSize: 10, color: T.palha, align: "center", margin: 0, isTextBox: true });
  });
  s.addText("Mediana da margem líquida das empresas, 12 meses (%)", { x: bx, y: base + 0.4, w: 4.5, h: 0.26, fontSize: 10, italic: true, color: T.palha, margin: 0, isTextBox: true });
  s.addNotes("Projeto de portfólio com dados públicos da CVM (DFP e ITR). Pergunta: depois do boom de commodities de 2021–22, quem segurou margem e onde ela se perdeu. O gráfico da capa é a mediana real da margem líquida de 12 meses das empresas, de dez/2020 a jun/2026: o pico de 2021–22 em ouro e a queda depois.");

  // 2. Contexto ----------------------------------------------------------------
  pres.addSection({ title: "Contexto" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Contexto" });
  s.addText("Contexto", { placeholder: "titulo" });
  s.addText("Por que olhar a margem depois do boom", { placeholder: "subtitulo" });
  progresso(s, 1);
  cartao(s, M, 1.7, 7.6, 5.15, "Pergunta de negócio", T.mata, T.mata);
  s.addShape(pres.shapes.OVAL, { x: M + 0.4, y: 2.05, w: 0.55, h: 0.55, fill: { color: T.lavoura }, line: { type: "none" }, objectName: "Círculo pergunta" });
  s.addImage({ data: I.pergunta, x: M + 0.53, y: 2.18, w: 0.29, h: 0.29, altText: "Ícone pergunta" });
  s.addText("PERGUNTA DE NEGÓCIO", { x: M + 1.15, y: 2.18, w: 5, h: 0.3, fontSize: 11, bold: true, color: T.sojaClara, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("2021 e 2022 foram anos de preço alto para as commodities agrícolas. Depois do boom, quem segurou margem e onde ela se perdeu: no custo, nas despesas ou no resultado financeiro?",
    { x: M + 0.4, y: 3.0, w: 6.8, h: 2.3, fontSize: 21, bold: true, color: T.cartao, margin: 0, valign: "top", isTextBox: true });
  s.addText("Quem usa a resposta: o analista de crédito ou de FP&A que precisa separar o que é ciclo (preço) do que é gestão (despesa e dívida).",
    { x: M + 0.4, y: 5.55, w: 6.8, h: 0.9, fontSize: 14, color: T.palha, margin: 0, valign: "top", isTextBox: true });
  const xr = 8.35, wr = W - M - xr;
  cartao(s, xr, 1.7, wr, 2.5, "Por que importa");
  rotulo(s, "Por que isso importa", xr + 0.25, 1.88, wr - 0.5);
  numero(s, "R$ 123 bi", "de receita em 12 meses (2025) nas 11 empresas com dados. Só a Raízen responde por 63%.", xr + 0.25, 2.25, wr - 0.5, 40);
  cartao(s, xr, 4.35, wr, 2.5, "Base analisada");
  rotulo(s, "Base analisada", xr + 0.25, 4.53, wr - 0.5);
  s.addText("12 empresas", { x: xr + 0.25, y: 4.92, w: wr - 0.5, h: 0.45, fontSize: 24, bold: true, color: T.mata, margin: 0, isTextBox: true });
  s.addText("4 segmentos: cana, grãos e terras, insumos e revenda, armazenagem. DFP e ITR da CVM de 2019 a jun/2026, 7.891 linhas trimestrais.",
    { x: xr + 0.25, y: 5.45, w: wr - 0.5, h: 1.2, fontSize: 13, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("A comparação entre empresas usa sempre os mesmos 12 meses do calendário (dez/2022 contra dez/2025), porque as usinas fecham o ano em março e a BrasilAgro em junho. A AgroGalaxy fica fora de 2025: está em recuperação judicial e não publicou o 4º trimestre.");

  // 3. Dados: da CVM ao painel --------------------------------------------------
  pres.addSection({ title: "Dados" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Dados" });
  s.addText("Da CVM ao painel", { placeholder: "titulo" });
  s.addText("Um pipeline em Python e um modelo Power BI conferido contra o pandas", { placeholder: "subtitulo" });
  progresso(s, 2);
  const etapas = [
    [I.cvm, "Fonte", "CVM: DFP e ITR", "Demonstrações anuais e trimestrais de 2019 a 2026, cerca de 330 MB de arquivos públicos."],
    [I.python, "Tratamento", "Pipeline em Python", "DRE consolidada, 4º trimestre = ano da DFP menos 9 meses do ITR, erro de sinal da fonte corrigido."],
    [I.modelo, "Modelo", "Power BI em TMDL", "16 tabelas, 61 medidas DAX, grupo de cálculo de 12 meses e parâmetros de cenário."],
    [I.painel, "Painel", "5 páginas", "Resumo, ponte da margem, DRE por empresa, evolução e simulador de preço e custo."],
  ];
  const ew = 2.75, eg = 0.44;
  etapas.forEach(([ic, tag, titulo, texto], i) => {
    const x = M + i * (ew + eg);
    cartao(s, x, 1.7, ew, 3.25, `Etapa ${titulo}`);
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 1.95, w: 0.55, h: 0.55, fill: { color: T.lavoura }, line: { type: "none" }, objectName: `Círculo ${tag}` });
    s.addImage({ data: ic, x: x + 0.38, y: 2.08, w: 0.29, h: 0.29, altText: `Ícone ${tag}` });
    rotulo(s, tag, x + 0.95, 2.08, ew - 1.1);
    s.addText(titulo, { x: x + 0.25, y: 2.7, w: ew - 0.5, h: 0.62, fontSize: 18, bold: true, color: T.mata, margin: 0, valign: "top", isTextBox: true });
    s.addText(texto, { x: x + 0.25, y: 3.4, w: ew - 0.5, h: 1.4, fontSize: 13, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
    if (i < 3) s.addImage({ data: I.seta, x: x + ew + 0.1, y: 3.15, w: 0.24, h: 0.24, altText: "Seta" });
  });
  cartao(s, M, 5.15, W - 2 * M, 1.7, "Conferência", T.palha, T.borda);
  rotulo(s, "Conferência", M + 0.3, 5.35, 3);
  s.addText("4 de 4", { x: M + 0.3, y: 5.7, w: 2.2, h: 0.75, fontSize: 40, bold: true, color: T.mata, margin: 0, isTextBox: true });
  s.addText("consultas DAX no Power BI Desktop batem com o cálculo em pandas nas 11 empresas: receita, lucro, margens, mediana, crescimento, DRE anual e simulador. Diferença máxima: 0,00005.",
    { x: M + 2.6, y: 5.62, w: 9.4, h: 1.0, fontSize: 14, color: T.tinta, margin: 0, valign: "middle", isTextBox: true });
  s.addNotes("A CVM não publica o 4º trimestre isolado: ele sai do ano da DFP menos o acumulado de 9 meses do ITR. No ITR de mar/2022 da BrasilAgro, o imposto veio com sinal trocado; o pipeline confere o acumulado com a soma dos trimestres e usa o valor corrigido do ITR seguinte. A conferência no Desktop achou um erro de mediana (a AgroGalaxy entrava com 3 trimestres), corrigido.");

  // 4. Q1 ----------------------------------------------------------------------
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Dados" });
  s.addText("Q1 · Quem segurou margem", { placeholder: "titulo" });
  s.addText("Ninguém: a margem líquida caiu nas 11 empresas", { placeholder: "subtitulo" });
  progresso(s, 2);
  const q1 = [["São Martinho", 17.3, 11.1], ["Kepler Weber", 21.1, 10.5], ["Vittia", 19.9, 8.1], ["Cerradinho Bio", 13.5, 7.7], ["SLC Agrícola", 13.9, 5.8],
    ["Três Tentos", 8.3, 4.9], ["Boa Safra", 10.3, 3.7], ["Nutriplant", 4.8, 3.2], ["Jalles Machado*", 47.5, 2.0], ["BrasilAgro", 11.0, -0.2], ["Raízen Energia", 0.2, -21.9]].reverse();
  slidePergunta(s, {
    grafico: (sl, x, y, w, h) => sl.addChart(pres.charts.BAR, [
      { name: "12 meses até dez/2022", labels: q1.map(r => r[0]), values: q1.map(r => r[1]) },
      { name: "12 meses até dez/2025", labels: q1.map(r => r[0]), values: q1.map(r => r[2]) }],
      { x, y, w, h, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 60,
        chartColors: [T.tinta3, T.lavoura], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
        valAxisMinVal: -30, valAxisMaxVal: 50, valAxisMajorUnit: 10, valAxisLabelFormatCode: "0",
        showLegend: true, legendPos: "t", title: "Margem líquida, 12 meses (%)", ...EIXO, objectName: "Gráfico Q1" }),
    fonteTxt: "Fonte: CVM (DFP e ITR). Margem líquida dos 12 meses até dez/2022 e até dez/2025. *Jalles: a base de 2022 tem R$ 526 mi de outras receitas num único trimestre.",
    destaque: ["11 de 11", "empresas terminaram 2025 com margem líquida menor que em 2022."],
    apoios: [["4,9%", "mediana da margem líquida em 2025, contra 12,3% em 2022"], ["−1,6 pp", "Nutriplant, a menor queda"]],
  });
  s.addNotes("Mesmo as melhores de 2025 (São Martinho e Kepler Weber, acima de 10%) perderam de 6 a 11 pontos. A Jalles tem a maior queda (−45,5 pp), mas a base de 2022 é inflada por uma receita fora do padrão num trimestre, que a CVM não detalha.");

  // 5. Q2 ----------------------------------------------------------------------
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Dados" });
  s.addText("Q2 · Onde a margem se perdeu", { placeholder: "titulo" });
  s.addText("As despesas pesaram mais nas 11 empresas; o custo, em 8", { placeholder: "subtitulo" });
  progresso(s, 2);
  const emp2 = ["Jalles Machado", "Raízen Energia", "Vittia", "BrasilAgro", "Kepler Weber", "SLC Agrícola", "Boa Safra", "São Martinho", "Cerradinho Bio", "Três Tentos", "Nutriplant"].reverse();
  const ponte = {
    "Operação": [-17.0, -3.5, -8.6, 5.6, -12.2, -2.7, -3.0, -10.0, 0.4, 0.0, -2.8],
    "Valor justo": [-5.0, 0, 0, -19.7, 0, 0.1, 0, 0, 3.0, 0, 0],
    "Venda de fazenda": [0, 0, 0, 5.7, 0, 0, 0, 0, 0, 0, 0],
    "Despesas": [-31.9, -8.5, -3.8, -5.0, -3.4, -4.9, -4.2, -7.1, -1.1, -4.5, -3.2],
    "Financeiro": [4.3, -5.2, -1.3, -4.7, -0.4, -4.0, -0.8, 2.5, -6.7, 3.0, -0.7],
    "IR e CSLL": [4.1, -4.8, 1.9, 7.0, 5.4, 3.4, 1.5, 8.4, -1.3, -1.8, 5.1],
  };
  slidePergunta(s, {
    grafico: (sl, x, y, w, h) => sl.addChart(pres.charts.BAR,
      Object.entries(ponte).map(([name, values]) => ({ name, labels: emp2, values: [...values].reverse() })),
      { x, y, w, h, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45,
        chartColors: [T.lavoura, T.soja, T.terra, T.irrigacao, T.ipe, T.tinta3], showValue: false,
        valAxisMinVal: -60, valAxisMaxVal: 30, valAxisMajorUnit: 10, valAxisLabelFormatCode: "0",
        showLegend: true, legendPos: "t", title: "Variação de cada parcela da margem, dez/2022 × dez/2025 (pp da receita)", ...EIXO, objectName: "Gráfico Q2" }),
    fonteTxt: "Fonte: CVM (DFP e ITR). Somadas, as seis parcelas dão a variação da margem líquida. Operação = margem bruta sem valor justo e sem venda de fazenda.",
    destaque: ["11 de 11", "empresas gastaram mais com despesas operacionais, em % da receita (de −1,1 a −31,9 pp)."],
    apoios: [["8 de 11", "perderam margem bruta da operação: custo ou preço"], ["−6,7 pp", "do financeiro na Cerradinho, que segurou o custo"]],
  });
  s.addNotes("A ponte separa a variação da margem líquida em seis parcelas: margem bruta da operação, valor justo de ativo biológico, venda de fazenda, despesas operacionais, resultado financeiro e imposto. As despesas pioraram em todas; a margem bruta da operação caiu em 8 (as exceções: BrasilAgro, Cerradinho e Três Tentos). O imposto costuma ajudar, porque acompanha o lucro menor.");

  // 6. Insight -----------------------------------------------------------------
  pres.addSection({ title: "Insight" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Insight" });
  s.addText("Insight principal", { placeholder: "titulo" });
  s.addText("Na BrasilAgro, o lucro vinha de vender terra, não de plantar", { placeholder: "subtitulo" });
  progresso(s, 3);
  cartao(s, M, 1.7, W - 2 * M, 1.45, "Insight em uma frase", T.mata, T.mata);
  s.addText("INSIGHT EM UMA FRASE", { x: M + 0.3, y: 1.85, w: 5, h: 0.28, fontSize: 11, bold: true, color: T.sojaClara, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("De 2022/23 a 2024/25, o ganho com venda de fazenda foi maior que o lucro antes dos impostos da BrasilAgro: sem ele, a empresa teria prejuízo nos três anos.",
    { x: M + 0.3, y: 2.2, w: W - 2 * M - 0.6, h: 0.85, fontSize: 17, bold: true, color: T.cartao, margin: 0, valign: "top", isTextBox: true });
  const anos = ["2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25", "2025/26"];
  cartao(s, M, 3.3, 7.6, 3.55, "Cartão do gráfico do insight");
  s.addChart(pres.charts.BAR, [
    { name: "Lucro antes dos impostos", labels: anos, values: [134, 298, 637, 282, 192, 125, -147] },
    { name: "Sem a venda de fazenda", labels: anos, values: [72, 245, 386, -64, -57, -55, -149] }],
    { x: M + 0.2, y: 3.42, w: 7.2, h: 3.0, barDir: "col", barGrouping: "clustered", barGapWidthPct: 55,
      chartColors: [T.lavoura, T.terra], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0",
      valAxisMinVal: -200, valAxisMaxVal: 700, valAxisMajorUnit: 100, valAxisLabelFormatCode: "0",
      showLegend: true, legendPos: "t", title: "BrasilAgro por ano fiscal, julho a junho (R$ mi)", ...EIXO, objectName: "Gráfico do insight" });
  fonte(s, "Fonte: CVM (DFP). O \"sem a venda\" tira o ganho bruto e não desconta o imposto sobre ele, que a CVM não separa.", M + 0.25, 6.45, 7.1);
  const xe = 8.35, we = W - M - xe;
  cartao(s, xe, 3.3, we, 3.55, "Evidência");
  rotulo(s, "Evidência", xe + 0.25, 3.48, we - 0.5);
  numero(s, "R$ 346 mi", "de ganho com venda de fazenda em 2022/23, acima do lucro antes dos impostos (R$ 282 mi). É o mesmo valor do release da empresa.", xe + 0.25, 3.85, we - 0.5, 40);
  s.addText("Em 2025/26 a venda caiu para R$ 2 mi, e o prejuízo da operação apareceu: −R$ 147 mi antes dos impostos.",
    { x: xe + 0.25, y: 5.85, w: we - 0.5, h: 0.85, fontSize: 12, italic: true, color: T.tinta2, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("A BrasilAgro compra terra barata, desenvolve a fazenda e vende depois. O ganho entra na receita como conta livre ('Ganho com venda de fazenda'), que o pipeline encontra pela descrição da conta. A margem líquida de 21% em 2022/23 e 2023/24 veio da venda de terra.");

  // 7. Q3 ----------------------------------------------------------------------
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Dados" });
  s.addText("Q3 · Quanto o preço pode cair", { placeholder: "titulo" });
  s.addText("Três empresas aguentam queda de 18% a 23%; duas já operam no vermelho", { placeholder: "subtitulo" });
  progresso(s, 2);
  const q3 = [["Cerradinho Bio", 23.4], ["SLC Agrícola", 21.2], ["São Martinho", 18.1], ["Kepler Weber", 13.0], ["Vittia", 8.8], ["Nutriplant", 3.6],
    ["Boa Safra", 3.5], ["Três Tentos", 3.3], ["BrasilAgro", 2.3], ["Jalles Machado", -0.9], ["Raízen Energia", -10.5]].reverse();
  slidePergunta(s, {
    grafico: (sl, x, y, w, h) => sl.addChart(pres.charts.BAR, [
        { name: "Folga até o EBIT zerar", labels: q3.map(r => `${r[0]} · ${br(r[1])}%`), values: q3.map(r => r[1] >= 0 ? r[1] : 0) },
        { name: "EBIT já negativo", labels: q3.map(r => `${r[0]} · ${br(r[1])}%`), values: q3.map(r => r[1] < 0 ? r[1] : 0) }],
      { x, y, w, h, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45,
        chartColors: [T.lavoura, T.terra], showValue: false,
        valAxisMinVal: -15, valAxisMaxVal: 30, valAxisMajorUnit: 5, valAxisLabelFormatCode: "0",
        showLegend: true, legendPos: "t", title: "Queda de preço que leva o EBIT a zero, 12 meses até dez/2025 (%)", ...EIXO, objectName: "Gráfico Q3" }),
    fonteTxt: "Fonte: simulador do painel. Preço sobre a receita de vendas (sem valor justo e venda de fazenda), custo e despesas parados, sem efeito no volume. Negativo: o EBIT já é negativo.",
    destaque: ["23,4%", "de queda de preço que a Cerradinho aguenta antes do prejuízo operacional."],
    apoios: [["3% a 4%", "de folga nas revendas, onde preço e custo andam juntos"], ["+10,5%", "de preço que a Raízen precisaria só para empatar"]],
  });
  s.addNotes("A medida 'Preço que zera o EBIT' diz quanto o preço pode cair, com custo e despesas parados, até o resultado operacional chegar a zero. Nas revendas a folga parece pequena, mas lá preço e custo andam juntos: o cenário que faz sentido mexe nos dois. Exemplo do simulador: na SLC, preço −10%, custo +5% e despesas −5% levam o lucro de R$ 565 mi a um prejuízo de R$ 152 mi.");

  // 8. Q4 ----------------------------------------------------------------------
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Dados" });
  s.addText("Q4 · A média do grupo", { placeholder: "titulo" });
  s.addText("Uma empresa decide a média: a Raízen tem 63% da receita", { placeholder: "subtitulo" });
  progresso(s, 2);
  const q4 = [["Raízen Energia", 77.0], ["Três Tentos", 16.4], ["SLC Agrícola", 9.8], ["São Martinho", 6.9], ["Cerradinho Bio", 4.2], ["Boa Safra", 2.6],
    ["Jalles Machado", 2.3], ["Kepler Weber", 1.5], ["BrasilAgro", 1.0], ["Vittia", 0.8], ["Nutriplant", 0.2]].reverse();
  slidePergunta(s, {
    grafico: (sl, x, y, w, h) => sl.addChart(pres.charts.BAR, [
        { name: "Raízen Energia", labels: q4.map(r => `${r[0]} · ${br(r[1])}`), values: q4.map(r => r[0] === "Raízen Energia" ? r[1] : 0) },
        { name: "Demais empresas", labels: q4.map(r => `${r[0]} · ${br(r[1])}`), values: q4.map(r => r[0] === "Raízen Energia" ? 0 : r[1]) }],
      { x, y, w, h, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45,
        chartColors: [T.mata, T.tinta3], showValue: false,
        valAxisMinVal: 0, valAxisMaxVal: 90, valAxisMajorUnit: 10, valAxisLabelFormatCode: "0",
        showLegend: true, legendPos: "t", title: "Receita dos 12 meses até dez/2025 (R$ bi)", ...EIXO, objectName: "Gráfico Q4" }),
    fonteTxt: "Fonte: CVM (DFP e ITR). Margem do grupo = soma dos lucros sobre a soma das receitas das 11 empresas. Mediana = empresa do meio.",
    destaque: ["−11,4%", "de margem líquida do grupo, pesando pela receita. A Raízen sozinha puxa a média para baixo."],
    apoios: [["4,9%", "mediana das 11 empresas em 2025 (Três Tentos)"], ["R$ 77 bi", "receita da Raízen, de R$ 123 bi do grupo"]],
  });
  s.addNotes("A pergunta é 'quem segurou margem', e a margem ponderada pela receita responde 'como foi a Raízen'. Por isso o painel mostra cada empresa e a mediana do segmento, e não só o total. Na conferência DAX, a mediana também pegou um erro: a AgroGalaxy entrava com 3 trimestres.");

  // 9. Implicações -------------------------------------------------------------
  pres.addSection({ title: "Implicações" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Implicações" });
  s.addText("Implicações", { placeholder: "titulo" });
  s.addText("O que esse resultado significa", { placeholder: "subtitulo" });
  progresso(s, 4);
  const cw = (W - 2 * M - 0.35) / 2;
  cartao(s, M, 1.7, cw, 5.15, "Para quem analisa");
  s.addShape(pres.shapes.OVAL, { x: M + 0.35, y: 2.0, w: 0.55, h: 0.55, fill: { color: T.lavoura }, line: { type: "none" }, objectName: "Círculo negócio" });
  s.addImage({ data: I.negocio, x: M + 0.48, y: 2.13, w: 0.29, h: 0.29, altText: "Ícone negócio" });
  rotulo(s, "Para quem analisa crédito ou FP&A", M + 1.05, 2.13, cw - 1.3);
  s.addText("A queda não foi só do ciclo de preço: as despesas pesaram mais nas 11 empresas, e a margem bruta da operação caiu em 8.",
    { x: M + 0.35, y: 2.95, w: cw - 0.7, h: 1.8, fontSize: 20, bold: true, color: T.mata, margin: 0, valign: "top", isTextBox: true });
  s.addText("Sem tirar o valor justo e a venda de fazenda, a margem da BrasilAgro e da Jalles conta uma história errada.",
    { x: M + 0.35, y: 4.95, w: cw - 0.7, h: 1.2, fontSize: 15, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
  const x2 = M + cw + 0.35;
  cartao(s, x2, 1.7, cw, 5.15, "Risco", T.cartao, T.soja);
  s.addShape(pres.shapes.OVAL, { x: x2 + 0.35, y: 2.0, w: 0.55, h: 0.55, fill: { color: T.soja }, line: { type: "none" }, objectName: "Círculo risco" });
  s.addImage({ data: await icone(fa.FaExclamationTriangle, "#" + T.tinta), x: x2 + 0.48, y: 2.12, w: 0.29, h: 0.29, altText: "Ícone risco" });
  rotulo(s, "Risco", x2 + 1.05, 2.13, cw - 1.3, T.tinta);
  s.addText("2 de 11", { x: x2 + 0.35, y: 2.85, w: cw - 0.7, h: 1.2, fontSize: 66, bold: true, color: T.mata, margin: 0, isTextBox: true });
  s.addText("empresas já têm EBIT negativo nos 12 meses até dez/2025. Raízen e Jalles precisariam de preço 10,5% e 0,9% maior só para empatar a operação.",
    { x: x2 + 0.35, y: 4.3, w: cw - 0.7, h: 1.9, fontSize: 16, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("Para crédito, a diferença entre ciclo e gestão muda a leitura do risco: preço volta, despesa e dívida ficam. A margem bruta da operação (sem valor justo e sem venda de fazenda) é a régua que separa o resultado de produzir e vender do resultado de reavaliar ativos.");

  // 10. Próximos passos ---------------------------------------------------------
  pres.addSection({ title: "Ação" });
  s = pres.addSlide({ masterName: "ESCURO", sectionTitle: "Ação" });
  s.addText("Próximos passos", { placeholder: "titulo" });
  s.addText("O que fazer com essa informação", { placeholder: "subtitulo" });
  progresso(s, 5, true);
  cartao(s, M, 1.7, 7.6, 5.15, "Ação recomendada", T.cartao, T.cartao);
  s.addShape(pres.shapes.OVAL, { x: M + 0.35, y: 2.0, w: 0.55, h: 0.55, fill: { color: T.lavoura }, line: { type: "none" }, objectName: "Círculo ação" });
  s.addImage({ data: I.acao, x: M + 0.48, y: 2.13, w: 0.29, h: 0.29, altText: "Ícone ação" });
  rotulo(s, "Ação recomendada", M + 1.05, 2.13, 5);
  s.addText("A cada trimestre, acompanhar despesas sobre receita e a folga de preço, e ler a margem bruta da operação antes da margem líquida.",
    { x: M + 0.35, y: 3.1, w: 6.9, h: 2.0, fontSize: 22, bold: true, color: T.mata, margin: 0, valign: "top", isTextBox: true });
  s.addText("O painel já faz as três coisas: a ponte da margem, a evolução trimestral e o simulador de preço e custo.",
    { x: M + 0.35, y: 5.35, w: 6.9, h: 1.0, fontSize: 15, color: T.tinta, margin: 0, valign: "top", isTextBox: true });
  const xa = 8.35, wa = W - M - xa;
  cartao(s, xa, 1.7, wa, 2.5, "Responsabilidade", T.lavoura, T.lavoura);
  s.addText("RESPONSABILIDADE", { x: xa + 0.25, y: 1.9, w: wa - 0.5, h: 0.3, fontSize: 11, bold: true, color: T.cartao, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("Analista de crédito ou de FP&A que acompanha o agro listado", { x: xa + 0.25, y: 2.35, w: wa - 0.5, h: 1.6, fontSize: 18, italic: true, color: T.cartao, margin: 0, valign: "top", isTextBox: true });
  cartao(s, xa, 4.35, wa, 2.5, "Prazo sugerido", T.lavoura, T.lavoura);
  s.addText("PRAZO SUGERIDO", { x: xa + 0.25, y: 4.55, w: wa - 0.5, h: 0.3, fontSize: 11, bold: true, color: T.cartao, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("A cada ITR da CVM: o pipeline refaz todas as tabelas em cerca de 15 segundos", { x: xa + 0.25, y: 5.0, w: wa - 0.5, h: 1.6, fontSize: 18, italic: true, color: T.cartao, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("Entregas do projeto: o pipeline em Python, o notebook de limpeza, o modelo Power BI em PBIP/TMDL com 61 medidas e as 5 páginas do painel, no tema Safra. O código e os dados tratados estão no GitHub.");

  await pres.writeFile({ fileName: SAIDA });
  await applyTheme(SAIDA, THEME);
  console.log("gravado", SAIDA);
})().catch(e => { console.error(e); process.exit(1); });
