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

// Layouts : titre toujours au même endroit, aligné à gauche
const titleOpts = (w) => ({
  name: "title",
  type: "title",
  x: X, y: TITLE_Y, w, h: 0.75,
  fontFace: THEME.headFontFace, fontSize: 30, bold: true,
  color: C.text1, align: "left", valign: "top", margin: 0,
});
pres.defineSlideMaster({
  title: "Couverture",
  background: { color: "FFFFFF" },
  objects: [{
    placeholder: {
      options: {
        name: "title", type: "title",
        x: X, y: 1.55, w: W_HALF, h: 1.0,
        fontFace: THEME.headFontFace, fontSize: 48, bold: true,
        color: C.text1, align: "left", valign: "top", margin: 0,
      },
      text: "",
    },
  }],
});
pres.defineSlideMaster({
  title: "Titre seul",
  background: { color: "FFFFFF" },
  objects: [{ placeholder: { options: titleOpts(W_FULL), text: "" } }],
});
pres.defineSlideMaster({
  title: "Titre seul - moitie gauche",
  background: { color: "FFFFFF" },
  objects: [{ placeholder: { options: titleOpts(W_HALF), text: "" } }],
});

// Aides
const body = { fontFace: THEME.bodyFontFace, isTextBox: true, margin: 0, align: "left", valign: "top" };
function card(slide, name, x, y, w, h, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08,
    fill: { color: opts.white ? C.background1 : C.background2 },
    line: opts.white ? { color: C.accent5, width: 0.75 } : { type: "none" },
    objectName: name,
  });
}
// Bloc « nom en bordeaux + description »
function labelBlock(slide, name, x, y, w, h, label, lines, sizes = { label: 18, text: 15 }) {
  const runs = [{
    text: label,
    options: { bold: true, color: C.accent1, fontSize: sizes.label, fontFace: THEME.headFontFace, breakLine: true, paraSpaceAfter: 4 },
  }];
  lines.forEach((t, i) => runs.push({
    text: t,
    options: { color: C.text2, fontSize: sizes.text, breakLine: i < lines.length - 1 },
  }));
  slide.addText(runs, { ...body, x, y, w, h, objectName: name });
}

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
  const s = pres.addSlide({ masterName: "Couverture", sectionTitle: "Introduction" });
  s.addText("Britannicus", { placeholder: "title" });
  s.addText("Jean Racine, 1669", {
    ...body, x: X, y: 2.65, w: W_HALF, h: 0.45, fontSize: 22, color: C.text2, objectName: "Sous-titre",
  });
  s.addText("Raphaël et Feodor", {
    ...body, x: X, y: 3.55, w: W_HALF, h: 0.4, fontSize: 18, bold: true, color: C.accent1, objectName: "Auteurs",
  });
  s.addNotes(NOTES[1]);
}

// ---------- 2. Introduction et problématique ----------
{
  const s = pres.addSlide({ masterName: "Titre seul", sectionTitle: "Introduction" });
  s.addText("Introduction et problématique", { placeholder: "title" });
  const b = (t) => ({ text: t, options: { bold: true, color: C.text1 } });
  const g = (t, br) => ({ text: t, options: { color: C.text2, breakLine: !!br } });
  s.addText([
    b("Rome, 55 apr. J.-C. : "), g("Néron, empereur à 17 ans", true),
    b("Agrippine"), g(" (sa mère)    "), b("Britannicus"), g(" (le véritable héritier)    "), b("Junie"), g(" (sa fiancée)"),
  ], { ...body, x: X, y: TOP, w: W_FULL, h: 0.7, fontSize: 16, paraSpaceAfter: 6, objectName: "Contexte" });

  card(s, "Carte problématique", X, 2.3, W_FULL, 1.2);
  s.addText([
    { text: "Problématique", options: { bold: true, fontSize: 14, color: C.accent1, breakLine: true, paraSpaceAfter: 4 } },
    { text: "Comment la parole révèle-t-elle la passion et les dilemmes qui mènent Néron au crime ?",
      options: { fontFace: THEME.headFontFace, italic: true, fontSize: 20, color: C.text1 } },
  ], { ...body, x: X + 0.25, y: 2.45, w: W_FULL - 0.5, h: 0.95, objectName: "Problématique" });

  const plan = ["L'art de la parole", "La passion", "Les dilemmes"];
  const bw = (W_FULL - 2 * 0.3) / 3;
  plan.forEach((t, i) => {
    const x = X + i * (bw + 0.3);
    card(s, `Carte plan ${i + 1}`, x, 3.85, bw, 0.9, { white: true });
    s.addText([
      { text: `${i + 1}.  `, options: { fontFace: THEME.headFontFace, bold: true, fontSize: 22, color: C.accent1 } },
      { text: t, options: { fontSize: 16, color: C.text1 } },
    ], { ...body, x: x + 0.2, y: 3.85, w: bw - 0.4, h: 0.9, valign: "middle", objectName: `Plan ${i + 1}` });
  });
  s.addNotes(NOTES[2]);
}

// ---------- 3. Vocabulaire ----------
{
  pres.addSection({ title: "Vocabulaire" });
  const s = pres.addSlide({ masterName: "Titre seul", sectionTitle: "Vocabulaire" });
  s.addText("Le vocabulaire utile", { placeholder: "title" });
  const mots = [
    ["Tragédie", "pièce sérieuse qui finit mal"],
    ["Classicisme", "ordre, raison, règles (XVIIe\u00A0siècle)"],
    ["Bienséances", "la violence est racontée, pas montrée"],
    ["Alexandrin", "vers de 12 syllabes"],
    ["Tirade", "longue prise de parole"],
    ["Rhétorique", "l'art de convaincre, séduire ou tromper"],
  ];
  const gap = 0.3;
  const cw = (W_FULL - 2 * gap) / 3;
  const ch = 1.5;
  mots.forEach(([m, d], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = X + col * (cw + gap), y = TOP + 0.05 + row * (ch + gap);
    card(s, `Carte ${m}`, x, y, cw, ch);
    labelBlock(s, m, x + 0.2, y + 0.22, cw - 0.4, ch - 0.4, m, [d], { label: 20, text: 15 });
  });
  s.addNotes(NOTES[3]);
}

// ---------- 4. L'art de la parole ----------
{
  pres.addSection({ title: "1. L'art de la parole" });
  const s = pres.addSlide({ masterName: "Titre seul - moitie gauche", sectionTitle: "1. L'art de la parole" });
  s.addText("L'art de la parole", { placeholder: "title" });
  const items = [
    ["Narcisse", "flatte et manipule"],
    ["Burrhus", "parle avec franchise"],
    ["Junie", "forcée de mentir pour sauver Britannicus"],
  ];
  items.forEach(([n, d], i) => labelBlock(s, n, X, TOP + i * 0.82, W_HALF, 0.75, n, [d]));
  card(s, "Carte idée clé", X, 4.05, W_HALF, 0.9);
  s.addText([
    { text: "Idée clé", options: { bold: true, fontSize: 14, color: C.accent1, breakLine: true, paraSpaceAfter: 2 } },
    { text: "La parole est un pouvoir", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1 } },
  ], { ...body, x: X + 0.2, y: 4.05, w: W_HALF - 0.4, h: 0.9, valign: "middle", objectName: "Idée clé" });
  s.addNotes(NOTES[4]);
}

// ---------- 5. La passion ----------
{
  pres.addSection({ title: "2. La passion" });
  const s = pres.addSlide({ masterName: "Titre seul - moitie gauche", sectionTitle: "2. La passion" });
  s.addText("La passion", { placeholder: "title" });
  labelBlock(s, "Néron", X, TOP, W_HALF, 1.1, "Néron", [
    "amour cruel : jalousie, désir de pouvoir",
    "veut dominer, pas protéger",
  ]);
  labelBlock(s, "Britannicus et Junie", X, 2.65, W_HALF, 0.75, "Britannicus et Junie", [
    "amour sincère, prêt au sacrifice",
  ]);
  card(s, "Carte idée clé", X, 3.7, W_HALF, 1.25);
  s.addText([
    { text: "Idée clé", options: { bold: true, fontSize: 14, color: C.accent1, breakLine: true, paraSpaceAfter: 2 } },
    { text: "Une passion qui détruit", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1, breakLine: true } },
    { text: "Une passion qui protège", options: { fontFace: THEME.headFontFace, fontSize: 20, color: C.text1 } },
  ], { ...body, x: X + 0.2, y: 3.7, w: W_HALF - 0.4, h: 1.25, valign: "middle", objectName: "Idée clé" });
  s.addNotes(NOTES[5]);
}

// ---------- 6. Les dilemmes ----------
{
  pres.addSection({ title: "3. Les dilemmes" });
  const s = pres.addSlide({ masterName: "Titre seul", sectionTitle: "3. Les dilemmes" });
  s.addText("Les dilemmes", { placeholder: "title" });
  const d = [
    ["Junie", "dire la vérité ou sauver Britannicus"],
    ["Burrhus", "rester loyal ou dire la vérité"],
    ["Agrippine", "soutenir son fils ou garder son pouvoir"],
    ["Néron", "rester raisonnable ou devenir tyran"],
  ];
  const gap = 0.3;
  const cw = (W_FULL - gap) / 2;
  const ch = 1.05;
  d.forEach(([n, t], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = X + col * (cw + gap), y = TOP + 0.05 + row * (ch + gap);
    card(s, `Carte ${n}`, x, y, cw, ch);
    labelBlock(s, n, x + 0.25, y + 0.2, cw - 0.5, ch - 0.3, n, [t], { label: 20, text: 16 });
  });
  s.addText([
    { text: "Dénouement : ", options: { bold: true, color: C.accent1 } },
    { text: "Britannicus empoisonné pendant un banquet de réconciliation", options: { color: C.text1 } },
  ], { ...body, x: X, y: 4.35, w: W_FULL, h: 0.45, fontSize: 18, objectName: "Dénouement" });
  s.addNotes(NOTES[6]);
}

// ---------- 7. Conclusion ----------
{
  pres.addSection({ title: "Conclusion" });
  const s = pres.addSlide({ masterName: "Titre seul", sectionTitle: "Conclusion" });
  s.addText("Conclusion", { placeholder: "title" });
  s.addText([
    { text: "La parole : ", options: { bold: true, color: C.text1 } },
    { text: "une arme et le miroir des passions", options: { color: C.text2, breakLine: true } },
    { text: "Passion et dilemmes ", options: { bold: true, color: C.text1 } },
    { text: "mènent au drame", options: { color: C.text2 } },
  ], { ...body, x: X, y: TOP, w: W_FULL, h: 0.9, fontSize: 18, paraSpaceAfter: 8, objectName: "Bilan" });

  const gap = 0.3;
  const cw = (W_FULL - gap) / 2;
  [["Corneille", "le devoir l'emporte"], ["Racine", "la passion l'emporte"]].forEach(([n, t], i) => {
    const x = X + i * (cw + gap);
    card(s, `Carte ${n}`, x, 2.85, cw, 1.6);
    s.addText([
      { text: n, options: { fontFace: THEME.headFontFace, bold: true, fontSize: 26, color: C.accent1, breakLine: true, paraSpaceAfter: 6 } },
      { text: t, options: { fontSize: 20, color: C.text1 } },
    ], { ...body, x: x + 0.3, y: 2.85, w: cw - 0.6, h: 1.6, valign: "middle", objectName: n });
  });
  s.addNotes(NOTES[7]);
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  if (APPLY_THEME) {
    const { applyTheme } = require(APPLY_THEME);
    await applyTheme(OUT, THEME);
  }
  console.log("OK", OUT);
})();
