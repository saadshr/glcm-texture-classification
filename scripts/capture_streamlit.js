/**
 * Parcours Playwright reproductible des captures réelles de la phase 09.
 * Exécuter cette fonction dans un client Playwright disposant de `page`.
 * Aucun import, aucune installation et aucun accès aux images Test.
 * Options : output (dossier existant), uploadPath, invalidUploadPath, group (1–4).
 */
async (page, options = {}) => {
  const { output = "docs/screenshots/09_streamlit", uploadPath, invalidUploadPath, group = 1 } = options;
  const captures = [];
  const settle = async () => {
    await page.waitForTimeout(450);
    await page.locator('[data-testid="stApp"][data-test-script-state="notRunning"]').waitFor({ timeout: 60000 });
    await page.waitForFunction(() => [...document.images].every(i => i.complete), { timeout: 30000 });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(700); // Les derniers deltas Streamlit et la mise en page des images.
    if (await page.locator('[data-testid="stException"]').count()) throw new Error("Exception Streamlit visible");
  };
  const visit = async (route) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.locator(`[data-testid="stSidebar"] a[href="${route}"]`).click();
    await settle();
  };
  const choose = async (label, value) => {
    // Streamlit ajoute la valeur courante au nom accessible du sélecteur.
    await page.getByRole("combobox", { name: new RegExp(label.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "$") }).click();
    await page.getByRole("option", { name: String(value), exact: true }).click();
    await settle();
  };
  const shot = async (name, focus) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await settle();
    if (!focus) {
      const box = await page.locator('[data-testid="stMainBlockContainer"]').boundingBox();
      await page.setViewportSize({ width: 1920, height: Math.max(1080, Math.ceil(box.height + 60)) });
      await settle();
      await page.locator('[data-testid="stMain"]').evaluate(e => { e.scrollTop = 0; });
    } else {
      await page.getByText(focus, { exact: true }).evaluate(e => e.scrollIntoView({ block: "start" }));
      await page.locator('[data-testid="stMain"]').evaluate(e => { e.scrollTop = Math.max(0, e.scrollTop - 60); });
    }
    await page.mouse.move(1880, 1040);
    await page.screenshot({ path: `${output}/${name}.png`, fullPage: true });
    captures.push({ file: `${name}.png`, viewport: page.viewportSize(), route: new URL(page.url()).pathname, focus: focus || null });
  };
  if (group === 1) {
    await page.goto("http://127.0.0.1:8501");
    await settle();
    await shot("01_dashboard");
    await visit("dataset");
    await shot("02_dataset_overview");
    await choose("Classe à explorer", "dotted");
    await page.getByRole("button", { name: "Validation", exact: true }).click();
    await settle();
    await shot("03_dataset_distribution");
    await visit("traitement");
    if (invalidUploadPath) {
      await page.locator('input[type="file"]').setInputFiles(invalidUploadPath);
      await settle();
      await page.getByText("Image illisible ou corrompue.", { exact: true }).waitFor();
    }
    if (uploadPath) await page.locator('input[type="file"]').setInputFiles(uploadPath);
    await settle();
    for (const [name, step] of [["04_rgb_original", "RGB originale"], ["05_grayscale_conversion", "Niveaux de gris"], ["06_quantification_16_levels", "Quantification"]]) {
      await page.getByRole("button", { name: step, exact: true }).click();
      await settle();
      await shot(name);
    }
  } else if (group === 2) {
    await visit("glcm");
    await page.getByRole("button", { name: "Orientée brute", exact: true }).click();
    await settle();
    for (const [index, angle] of [[7, 0], [8, 45], [9, 90], [10, 135]]) {
      await choose("Orientation (degrés)", angle);
      await shot(`${String(index).padStart(2, "0")}_glcm_${angle}_degrees`);
    }
    await choose("Orientation (degrés)", 0);
    await page.getByRole("button", { name: "Normalisée", exact: true }).click();
    await settle();
    await shot("11_glcm_normalized_matrix");
    await page.getByText("Comparer les quatre directions à la même distance", { exact: true }).click();
    await settle();
    if (await page.locator('[data-testid="stMain"] img').count() < 6) throw new Error("Comparaison directionnelle incomplète");
  } else if (group === 3) {
    await visit("caracteristiques");
    await shot("12_six_descriptors");
    await choose("Descripteur à comparer", "Entropie");
    await shot("13_feature_vector_72", "Construire le vecteur de 72 caractéristiques");
    await visit("classification");
    await page.getByRole("button", { name: /Lancer la prédiction/ }).click();
    await settle();
    await page.locator('.prediction-result strong').waitFor();
    await shot("14_svm_prediction");
    const eight = await page.locator('.prediction-result strong').innerText();
    await choose("Protocole d'inférence", "SVM complémentaire · 4 classes");
    await page.getByRole("button", { name: /Lancer la prédiction/ }).click();
    await settle();
    const four = await page.locator('.prediction-result strong').innerText();
    if (!["knitted", "cracked", "striped", "fibrous"].includes(four)) throw new Error("Classe quatre classes invalide");
    captures.push({ qualitative_predictions: { eight, four }, ground_truth: null });
  } else if (group === 4) {
    await visit("evaluation");
    await choose("Résultat historique affiché", "Validation · SVM");
    await shot("15_model_comparison");
    await choose("Résultat historique affiché", "Test final · SVM seul");
    await shot("16_confusion_matrix_8_classes");
    await page.getByRole("button", { name: "Sélection · phase 07", exact: true }).click();
    await settle();
    await shot("17_feature_selection_comparison");
    await page.getByRole("button", { name: "4 classes · phase 08", exact: true }).click();
    await settle();
    await shot("18_four_class_experiment");
    await shot("19_confusion_matrix_4_classes", "Validation historique du SVM retenu sur Train");
    await visit("methodologie");
    await shot("20_about_limitations");
    await page.setViewportSize({ width: 1024, height: 1366 });
    await settle();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    if (overflow) throw new Error("Débordement horizontal de la page tablette");
    captures.push({ tablet: { width: 1024, height: 1366, horizontal_overflow: overflow } });
    await page.setViewportSize({ width: 1920, height: 1080 });
  }
  return captures;
}
