"use strict";

const byId = (id) => document.getElementById(id);
const plan = byId("plan");
const picker = byId("file");
const drop = byId("drop");
let activeFile;
let busy = false;

function showStatus(message, error = false) {
  const status = byId("status");
  status.textContent = message;
  status.classList.toggle("error", error);
}

function updateButtons() {
  byId("scan").disabled = busy || !activeFile;
  byId("build").disabled = busy || !activeFile || !plan.value.trim();
  byId("demo").disabled = busy;
  picker.disabled = busy;
  plan.readOnly = busy;
}

function select(file) {
  if (!file) return;
  if (!/\.(jar|zip)$/i.test(file.name) || file.size > 64 * 1024 * 1024 || file.size === 0) {
    activeFile = undefined;
    byId("filename").textContent = "Seleccionar archivo";
    byId("analysis").hidden = true;
    updateButtons();
    showStatus("Selecciona un JAR o ZIP de entre 1 byte y 64 MiB.", true);
    return;
  }
  activeFile = file;
  byId("filename").textContent = file.name;
  byId("analysis").hidden = true;
  showStatus("");
  updateButtons();
}

async function request(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.error || `Error HTTP ${response.status}.`);
  }
  return response;
}

async function run(message, action) {
  if (busy) return;
  busy = true;
  updateButtons();
  showStatus(message);
  try {
    await action();
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    busy = false;
    updateButtons();
  }
}

async function scan() {
  const response = await request("/api/analyze", {method: "POST", body: activeFile});
  const data = await response.json();
  const counts = byId("counts");
  counts.replaceChildren();
  for (const [label, count] of [
    ["Clases compiladas", data.clases], ["Fuentes Java", data.fuentes_java],
    ["Texturas", data.texturas], ["Idiomas", data.idiomas]
  ]) {
    const term = document.createElement("dt");
    term.textContent = label;
    const detail = document.createElement("dd");
    detail.textContent = count;
    counts.append(term, detail);
  }
  const findings = byId("findings");
  findings.textContent = [
    ...data.mods.map((mod) => [mod.name || mod.modid, mod.version, mod.mcversion].filter(Boolean).join(" · ")),
    ...Object.entries(data.sistemas_detectados || {}).map(([name, paths]) => `${name}: ${paths.join(", ")}`),
    ...(data.adaptador ? [`Adaptador detectado: ${data.adaptador}`] : []),
    ...data.avisos, ...data.ejemplos_de_codigo,
  ].join("\n");
  findings.hidden = !findings.textContent;
  byId("analysis").hidden = false;
  showStatus("Inventario listo.");
}

picker.addEventListener("change", () => select(picker.files[0]));
plan.addEventListener("input", updateButtons);
for (const event of ["dragover", "dragleave", "drop"]) {
  drop.addEventListener(event, (input) => {
    input.preventDefault();
    drop.classList.toggle("drag", event === "dragover" && !busy);
    if (event === "drop" && !busy) select(input.dataTransfer.files[0]);
  });
}
byId("scan").addEventListener("click", () => run("Analizando el archivo…", scan));
byId("demo").addEventListener("click", () => run("Cargando el ejemplo…", async () => {
  const [archive, template] = await Promise.all([request("/ejemplo-legado.zip"), request("/ejemplo.json")]);
  plan.value = await template.text();
  select(new File([await archive.blob()], "ejemplo-legado.zip"));
  await scan();
}));
byId("build").addEventListener("click", () => run("Generando el mod…", async () => {
  const config = new TextEncoder().encode(plan.value);
  if (config.length > 256 * 1024) throw new Error("El plan supera 256 KiB.");
  const size = new DataView(new ArrayBuffer(4));
  size.setUint32(0, config.length);
  const response = await request("/api/convert", {method: "POST", body: new Blob([size.buffer, config, activeFile])});
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = response.headers.get("Content-Disposition")?.match(/filename="([^"]+)"/)?.[1] || "portcraft-26.3.jar";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
  const count = (field) => response.headers.get(`X-PortCraft-${field}`) || "0";
  showStatus(`JAR generado. Objetos: ${count("items")} · Bloques: ${count("blocks")} · Mobs: ${count("mobs")} · Texturas originales: ${count("texturas_originales")} · Recetas: ${count("recetas")} · Avisos en el informe: ${count("avisos")}.`);
}));

plan.value = JSON.stringify({
  source: "1.7.10", id: "mi_mod", name: "Mi mod",
  import_java: true, aliases: {}, items: [], blocks: [], recipes: []
}, null, 2);
