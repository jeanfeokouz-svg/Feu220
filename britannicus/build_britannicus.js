// Génère Britannicus.pptx (exposé de français, 16:9)
// Usage : node build_britannicus.js <dossier_sortie> <chemin_apply_theme.js>
const path = require("path");
const pptxgen = require("pptxgenjs");

const OUT_DIR = process.argv[2] || ".";
const APPLY_THEME = process.argv[3];
const OUT = path.join(OUT_DIR, "Britannicus.pptx");

const THEME = {
  name: "Britannicus",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "2B1B2E", // prune foncé : titres
    lt1: "FFFFFF", // fond blanc
    dk2: "5A4A5C", // gris-violet : texte secondaire
    lt2: "F4EFF3", // fond des cartes
    accent1: "8C2F39", // bordeaux
    accent2: "5A4A5C",
    accent3: "2B1B2E",
    accent4: "B08A93",
    accent5: "D9CFD7",
    accent6: "6E5A70",
    hlink: "8C2F39",
    folHlink: "5A4A5C",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Britannicus";
pres.author = "Raphaël et Feodor";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// Grille
const X = 0.6; // marge gauche commune
const W_FULL = 8.8;
const W_HALF = 4.2; // la moitié droite (x >= 5) reste vide
const TITLE_Y = 0.45;
const TOP = 1.45; // début du contenu

// Un seul layout vide (fond blanc). Tout est positionné explicitement sur chaque
// diapo, sans héritage de placeholder : les lecteurs mobiles (aperçu iPhone,
// Keynote, etc.) respectent mieux les positions et tailles écrites en dur.
pres.defineSlideMaster({ title: "Blanc", background: { color: "FFFFFF" }, objects: [] });

const body = { fontFace: THEME.bodyFontFace, isTextBox: true, margin: 0, align: "left", valign: "top", fit: "none" };
const TITLE_STYLE = { fontFace: THEME.headFontFace, fontSize: 30, bold: true, color: C.text1 };

function newSlide(section, title, half) {
  const s = pres.addSlide({ masterName: "Blanc", sectionTitle: section });
  if (title) {
    s.addText(title, {
      ...body, ...TITLE_STYLE, x: X, y: TITLE_Y, w: half ? W_HALF : W_FULL, h: 0.7,
      valign: "top", objectName: "Titre",
    });
  }
  return s;
}
// Carte = une seule forme qui contient son texte (le texte ne peut pas se décaler de sa carte)
function card(slide, name, runs, x, y, w, h, opts = {}) {
  slide.addText(runs, {
    shape: pres.shapes.RECTANGLE,
    x, y, w, h,
    fill: { color: opts.white ? C.background1 : C.background2 },
    line: opts.white ? { color: C.accent5, width: 0.75 } : { type: "none" },
    fontFace: THEME.bodyFontFace, align: "left", valign: opts.valign || "middle",
    margin: opts.margin || [16, 16, 10, 10], fit: "none",
    objectName: name,
  });
}
const lbl = (t, size = 18, br = true) => ({
  text: t, options: { fontFace: THEME.headFontFace, bold: true, color: C.accent1, fontSize: size, breakLine: br, paraSpaceAfter: 4 },
});
const txt = (t, size = 15, color = C.text2, br = false) => ({ text: t, options: { color, fontSize: size, breakLine: br } });
const key = (t) => ({ text: t, options: { bold: true, fontSize: 14, color: C.accent1, breakLine: true, paraSpaceAfter: 2 } });

// ---------- Notes de l'orateur (brouillon à remplacer par votre texte) ----------
const NOTES = {
  1: `RAPHAËL
Bonjour à tous. Je suis Raphaël, et voici Feodor.
Aujourd'hui, nous allons vous présenter Britannicus, une tragédie de Jean Racine, jouée pour la première fois en 1669.
C'est la première pièce de Racine qui se passe à Rome. Elle montre un moment précis : celui où le jeune empereur Néron, jusque-là vertueux, bascule dans le crime.`,

  2: `RAPHAËL
L'action se passe à Rome, en 55 après Jésus-Christ, en une seule journée, dans le palais de Néron.
Néron est un très jeune empereur. Sa mère, Agrippine, l'a fait monter sur le trône à la place de Britannicus, le fils de l'empereur Claude, qui était le véritable héritier.
Britannicus aime Junie, et Junie l'aime en retour. Mais Néron fait enlever Junie pendant la nuit et tombe amoureux d'elle.
D'où notre problématique : comment la parole révèle-t-elle la passion et les dilemmes qui mènent Néron au crime ?
Nous verrons d'abord l'art de la parole, ensuite la passion, et enfin les dilemmes des personnages.
Mais avant cela, Feodor va vous expliquer quelques mots utiles.`,

  3: `FEODOR
Voici six mots qui vont nous servir pendant l'exposé.
Une tragédie, c'est une pièce sérieuse, avec des personnages nobles, qui finit mal.
Le classicisme, c'est le grand mouvement du XVIIe siècle : on cherche l'ordre, la raison, et on respecte des règles, comme la règle des trois unités : un lieu, une journée, une action.
Les bienséances interdisent de choquer le spectateur : la violence n'est pas montrée sur scène, elle est racontée. Par exemple, on ne voit pas mourir Britannicus : on l'apprend par un récit.
L'alexandrin est le vers de douze syllabes, utilisé dans toute la pièce.
Une tirade est une longue prise de parole d'un seul personnage.
Et la rhétorique, c'est l'art de bien parler pour convaincre, séduire… ou tromper. C'est justement notre première partie.`,

  4: `RAPHAËL
Dans Britannicus, les personnages agissent surtout en parlant.
Narcisse est le gouverneur de Britannicus, mais il le trahit en secret. Il flatte Néron et le manipule : il lui fait croire qu'il est faible s'il obéit à sa mère ou à Burrhus.
Burrhus, le gouverneur de Néron, est tout l'inverse : il parle avec franchise, même quand cela déplaît à l'empereur. Il essaie de le ramener vers la vertu.
Junie, elle, est forcée de mentir : Néron, caché, l'écoute parler à Britannicus. Pour le sauver, elle doit faire semblant de ne plus l'aimer.
L'idée clé, c'est donc que la parole est un pouvoir : elle peut guider vers le bien, mais aussi tromper et pousser au crime.`,

  5: `FEODOR
La parole révèle aussi la passion des personnages.
L'amour de Néron pour Junie est cruel. Il naît en la voyant enlevée et en larmes, et il se mêle tout de suite de jalousie envers Britannicus et d'un désir de pouvoir.
Néron ne cherche pas à protéger Junie : il veut la dominer, la posséder, et éliminer son rival.
À l'inverse, Britannicus et Junie s'aiment sincèrement. Junie est prête à se sacrifier pour protéger Britannicus : elle finira par se réfugier chez les Vestales pour échapper à Néron.
On a donc deux visages de la passion : une passion qui détruit, celle de Néron, et une passion qui protège, celle des deux jeunes amants.`,

  6: `RAPHAËL
Les personnages sont aussi déchirés par des dilemmes, c'est-à-dire des choix impossibles.
Junie doit choisir entre dire la vérité à Britannicus ou le sauver en lui mentant.
Burrhus hésite entre rester loyal à son empereur et lui dire la vérité, au risque de lui déplaire.

FEODOR
Agrippine veut-elle vraiment soutenir son fils, ou surtout garder son propre pouvoir sur lui ?
Et Néron, enfin, doit choisir entre rester un empereur raisonnable ou devenir un tyran. À la fin, Narcisse l'emporte sur Burrhus.
Le dénouement est terrible : Néron fait semblant de se réconcilier avec Britannicus, et l'empoisonne pendant le banquet de réconciliation. Comme le veulent les bienséances, cette mort est racontée, pas montrée.`,

  7: `FEODOR
Pour conclure, dans Britannicus, la parole est à la fois une arme, qui sert à manipuler et à tuer, et un miroir, qui révèle les passions des personnages.
Ce sont la passion et les dilemmes qui mènent au drame : Néron choisit de suivre ses désirs plutôt que la raison.
On peut comparer avec Corneille, l'autre grand auteur tragique du XVIIe siècle : chez lui, les héros finissent par faire passer le devoir avant tout. Chez Racine, au contraire, c'est la passion qui l'emporte.

RAPHAËL
Merci de nous avoir écoutés. Avez-vous des questions ?`,
};

// ---------- 1. Titre ----------
{
  pres.addSection({ title: "Introduction" });
  const s = newSlide("Introduction", null);
  // Un seul bloc : les trois lignes ne peuvent pas se chevaucher
  s.addText([
    { text: "Britannicus", options: { fontFace: THEME.headFontFace, bold: true, fontSize: 40, color: C.text1, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Jean Racine, 1669", options: { fontSize: 22, color: C.text2, breakLine: true, paraSpaceAfter: 30 } },
    { text: "Raphaël et Feodor", options: { fontSize: 18, bold: true, color: C.accent1 } },
  ], { ...body, x: X, y: 1.7, w: W_HALF, h: 2.6, objectName: "Couverture" });
  s.addNotes(NOTES[1]);
}

// ---------- 2. Introduction et problématique ----------
{
  const s = newSlide("Introduction", "Introduction et problématique");
  const b = (t) => ({ text: t, options: { bold: true, color: C.text1 } });
  const g = (t, br) => ({ text: t, options: { color: C.text2, breakLine: !!br } });
  s.addText([
    b("Rome, 55 apr. J.-C. : "), g("Néron, empereur à 17 ans", true),
    b("Agrippine"), g(" (sa mère)   "), b("Britannicus"), g(" (le véritable héritier)   "), b("Junie"), g(" (sa fiancée)"),
  ], { ...body, x: X, y: TOP - 0.1, w: W_FULL, h: 0.75, fontSize: 16, paraSpaceAfter: 6, objectName: "Contexte" });

  card(s, "Problématique", [
    key("Problématique"),
    { text: "Comment la parole révèle-t-elle la passion et les dilemmes qui mènent Néron au crime ?",
      options: { fontFace: THEME.headFontFace, italic: true, fontSize: 19, color: C.text1 } },
  ], X, 2.25, W_FULL, 1.35);

  const plan = ["L'art de la parole", "La passion", "Les dilemmes"];
  const bw = (W_FULL - 2 * 0.3) / 3;
  plan.forEach((t, i) => {
    card(s, `Plan ${i + 1}`, [
      { text: `${i + 1}.  `, options: { fontFace: THEME.headFontFace, bold: true, fontSize: 22, color: C.accent1 } },
      { text: t, options: { fontSize: 16, color: C.text1 } },
    ], X + i * (bw + 0.3), 3.9, bw, 0.9, { white: true });
  });
  s.addNotes(NOTES[2]);
}

// ---------- 3. Vocabulaire ----------
{
  pres.addSection({ title: "Vocabulaire" });
  const s = newSlide("Vocabulaire", "Le vocabulaire utile");
  const mots = [
    ["Tragédie", "pièce sérieuse qui finit mal"],
    ["Classicisme", "ordre, raison, règles (XVIIe siècle)"],
    ["Bienséances", "la violence est racontée, pas montrée"],
    ["Alexandrin", "vers de 12 syllabes"],
    ["Tirade", "longue prise de parole"],
    ["Rhétorique", "l'art de convaincre, séduire ou tromper"],
  ];
  const gap = 0.3, cw = (W_FULL - 2 * gap) / 3, ch = 1.55;
  mots.forEach(([m, d], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    card(s, m, [lbl(m, 20), txt(d, 15)], X + col * (cw + gap), TOP + 0.05 + row * (ch + gap), cw, ch,
      { valign: "top", margin: [14, 14, 10, 14] });
  });
  s.addNotes(NOTES[3]);
}

// ---------- 4. L'art de la parole ----------
{
  pres.addSection({ title: "1. L'art de la parole" });
  const s = newSlide("1. L'art de la parole", "L'art de la parole", true);
  const items = [
    ["Narcisse", "flatte et manipule"],
    ["Burrhus", "parle avec franchise"],
    ["Junie", "forcée de mentir pour sauver Britannicus"],
  ];
  const runs = [];
  items.forEach(([n, d], i) => {
    runs.push(lbl(n, 18));
    runs.push({ text: d, options: { color: C.text2, fontSize: 15, breakLine: i < items.length - 1, paraSpaceAfter: 14 } });
  });
  s.addText(runs, { ...body, x: X, y: TOP, w: W_HALF, h: 2.45, objectName: "Personnages" });
  card(s, "Idée clé", [
    key("Idée clé"),
    { text: "La parole est un pouvoir", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1 } },
  ], X, 4.05, W_HALF, 0.95);
  s.addNotes(NOTES[4]);
}

// ---------- 5. La passion ----------
{
  pres.addSection({ title: "2. La passion" });
  const s = newSlide("2. La passion", "La passion", true);
  s.addText([
    lbl("Néron", 18),
    { text: "amour cruel : jalousie, désir de pouvoir", options: { color: C.text2, fontSize: 15, breakLine: true } },
    { text: "veut dominer, pas protéger", options: { color: C.text2, fontSize: 15, breakLine: true, paraSpaceAfter: 14 } },
    lbl("Britannicus et Junie", 18),
    { text: "amour sincère, prêt au sacrifice", options: { color: C.text2, fontSize: 15 } },
  ], { ...body, x: X, y: TOP, w: W_HALF, h: 2.0, objectName: "Personnages" });
  card(s, "Idée clé", [
    key("Idée clé"),
    { text: "Une passion qui détruit", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1, breakLine: true } },
    { text: "Une passion qui protège", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1 } },
  ], X, 3.7, W_HALF, 1.3);
  s.addNotes(NOTES[5]);
}

// ---------- 6. Les dilemmes ----------
{
  pres.addSection({ title: "3. Les dilemmes" });
  const s = newSlide("3. Les dilemmes", "Les dilemmes");
  const d = [
    ["Junie", "dire la vérité ou sauver Britannicus"],
    ["Burrhus", "rester loyal ou dire la vérité"],
    ["Agrippine", "soutenir son fils ou garder son pouvoir"],
    ["Néron", "rester raisonnable ou devenir tyran"],
  ];
  const gap = 0.3, cw = (W_FULL - gap) / 2, ch = 1.2;
  d.forEach(([n, t], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    card(s, n, [lbl(n, 20), txt(t, 15)], X + col * (cw + gap), TOP + row * (ch + gap), cw, ch);
  });
  s.addText([
    { text: "Dénouement : ", options: { bold: true, color: C.accent1 } },
    { text: "Britannicus empoisonné pendant un banquet de réconciliation", options: { color: C.text1 } },
  ], { ...body, x: X, y: 4.5, w: W_FULL, h: 0.6, fontSize: 17, objectName: "Dénouement" });
  s.addNotes(NOTES[6]);
}

// ---------- 7. Conclusion ----------
{
  pres.addSection({ title: "Conclusion" });
  const s = newSlide("Conclusion", "Conclusion");
  s.addText([
    { text: "La parole : ", options: { bold: true, color: C.text1 } },
    { text: "une arme et le miroir des passions", options: { color: C.text2, breakLine: true } },
    { text: "Passion et dilemmes ", options: { bold: true, color: C.text1 } },
    { text: "mènent au drame", options: { color: C.text2 } },
  ], { ...body, x: X, y: TOP, w: W_FULL, h: 1.0, fontSize: 18, paraSpaceAfter: 8, objectName: "Bilan" });

  const gap = 0.3, cw = (W_FULL - gap) / 2;
  [["Corneille", "le devoir l'emporte"], ["Racine", "la passion l'emporte"]].forEach(([n, t], i) => {
    card(s, n, [lbl(n, 26), txt(t, 20, C.text1)], X + i * (cw + gap), 2.85, cw, 1.6, { margin: [22, 22, 12, 12] });
  });
  s.addNotes(NOTES[7]);
}

// Compatibilité avec l'aperçu iPhone (Coup d'œil / Fichiers) : il confond les formes
// qui portent le même identifiant sur des diapos différentes. On rend chaque
// identifiant unique dans tout le fichier, et on écrit « pas de contour » en clair.
async function fixForViewers(file) {
  const fs = require("fs");
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const slides = Object.keys(zip.files).filter((f) => /^ppt\/slides\/slide\d+\.xml$/.test(f));
  for (const f of slides) {
    const n = Number(f.match(/slide(\d+)\.xml/)[1]);
    let xml = await zip.file(f).async("string");
    xml = xml.replace(/<p:cNvPr id="(\d+)"/g, (m, id) => (id === "1" ? m : `<p:cNvPr id="${n * 1000 + Number(id)}"`));
    xml = xml.replace(/<a:ln><\/a:ln>/g, "<a:ln><a:noFill/></a:ln>");
    zip.file(f, xml);
  }
  // Nouvelle archive sans entrées de dossiers (gênent certains services en ligne)
  const out = new JSZip();
  for (const f of Object.keys(zip.files)) {
    if (!zip.files[f].dir) out.file(f, await zip.file(f).async("nodebuffer"), { createFolders: false });
  }
  fs.writeFileSync(file, await out.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  if (APPLY_THEME) {
    const { applyTheme } = require(APPLY_THEME);
    await applyTheme(OUT, THEME);
  }
  await fixForViewers(OUT);
  console.log("OK", OUT);
})();
