"use strict";

const sourcePicker = document.querySelector("#batch-files");
const batchButton = document.querySelector("#batch-run");
const batchStatus = document.querySelector("#batch-status");
const failures = document.querySelector("#batch-failures");
const resultsPanel = document.querySelector("#batch-results");
const downloads = document.querySelector("#batch-downloads");
const downloadUrls = [];
const fallbackPicker = document.querySelector("#batch-source");
const encoder = new TextEncoder();
const decoder = new TextDecoder();

const crcTable = Uint32Array.from({length: 256}, (_, index) => {
  let value = index;
  for (let bit = 0; bit < 8; bit++) {
    value = (value >>> 1) ^ ((value & 1) ? 0xedb88320 : 0);
  }
  return value;
});

function checksum(data) {
  let crc = 0xffffffff;
  for (const byte of data) crc = (crc >>> 8) ^ crcTable[(crc ^ byte) & 255];
  return (crc ^ 0xffffffff) >>> 0;
}

function zip(entries) {
  const body = [];
  const central = [];
  let offset = 0;
  let centralSize = 0;
  for (const [name, data] of entries) {
    const path = encoder.encode(name);
    const crc = checksum(data);
    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true);
    local.setUint16(4, 20, true);
    local.setUint16(6, 0x0800, true);
    local.setUint16(12, 33, true);
    local.setUint32(14, crc, true);
    local.setUint32(18, data.length, true);
    local.setUint32(22, data.length, true);
    local.setUint16(26, path.length, true);
    const index = new DataView(new ArrayBuffer(46));
    index.setUint32(0, 0x02014b50, true);
    index.setUint16(4, 20, true);
    index.setUint16(6, 20, true);
    index.setUint16(8, 0x0800, true);
    index.setUint16(14, 33, true);
    index.setUint32(16, crc, true);
    index.setUint32(20, data.length, true);
    index.setUint32(24, data.length, true);
    index.setUint16(28, path.length, true);
    index.setUint32(42, offset, true);
    body.push(local.buffer, path, data);
    central.push(index.buffer, path);
    offset += local.byteLength + path.length + data.length;
    centralSize += index.byteLength + path.length;
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, entries.length, true);
  end.setUint16(10, entries.length, true);
  end.setUint32(12, centralSize, true);
  end.setUint32(16, offset, true);
  return new Blob([...body, ...central, end.buffer], {type: "application/zip"});
}

function jsonBytes(value) {
  return encoder.encode(JSON.stringify(value, null, 2) + "\n");
}

async function convertFile(file, fallback) {
  try {
    const query = new URLSearchParams({nombre: file.name, origen: fallback});
    const response = await fetch(`/api/auto?${query}`, {method: "POST", body: file});
    if (!response.ok) {
      const failure = await response.json().catch(() => ({}));
      throw new Error(failure.error || `Error HTTP ${response.status}.`);
    }
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength < 4) throw new Error("La respuesta del conversor está incompleta.");
    const end = 4 + new DataView(bytes).getUint32(0);
    if (end >= bytes.byteLength) throw new Error("La respuesta del conversor está incompleta.");
    const data = JSON.parse(decoder.decode(new Uint8Array(bytes, 4, end - 4)));
    return {...data, jar: new Uint8Array(bytes, end)};
  } catch (error) {
    return {error: error.message};
  }
}

function clearDownloads() {
  for (const url of downloadUrls.splice(0)) URL.revokeObjectURL(url);
  downloads.replaceChildren();
  resultsPanel.hidden = true;
}

function addDownload(data, filename, label = filename) {
  const url = URL.createObjectURL(data);
  downloadUrls.push(url);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.textContent = label;
  const row = document.createElement("li");
  row.append(link);
  downloads.append(row);
  return link;
}

async function runBatch() {
  const files = [...sourcePicker.files];
  const size = files.reduce((sum, file) => sum + file.size, 0);
  if (!files.length) { batchStatus.textContent = "Selecciona al menos un archivo."; return; }
  if (files.length > 64 || size > 128 * 1024 * 1024) {
    batchStatus.textContent = "Selecciona hasta 64 archivos y 128 MiB por lote.";
    return;
  }
  sourcePicker.disabled = true;
  fallbackPicker.disabled = true;
  batchButton.disabled = true;
  clearDownloads();
  failures.replaceChildren();
  failures.hidden = true;
  const results = new Array(files.length);
  const fallback = fallbackPicker.value;
  let next = 0;
  let processed = 0;
  batchStatus.textContent = `Procesados 0 de ${files.length}…`;

  async function worker() {
    while (next < files.length) {
      const index = next++;
      results[index] = await convertFile(files[index], fallback);
      processed++;
      batchStatus.textContent = `Procesados ${processed} de ${files.length}…`;
    }
  }

  try {
    await Promise.all([worker(), worker()]);
    const ids = new Set();
    const entries = [];
    const adaptations = [];
    const jarLinks = [];
    const mods = results.map(({summary, plan, report, jar, error}, index) => {
      const entrada = files[index].name;
      if (summary && ids.has(summary.mod)) error = `ID Fabric repetido: ${summary.mod}.`;
      if (error) {
        const row = document.createElement("li");
        row.textContent = `${entrada}: ${error}`;
        failures.append(row);
        return {entrada, ...summary, estado: "error", error};
      }
      ids.add(summary.mod);
      if (summary.adaptador) adaptations.push(`${summary.adaptador}: ${summary.cobertura}`);
      const planPath = `planes/${index + 1}.json`;
      const reportPath = `informes/${index + 1}.json`;
      entries.push([`mods/${summary.archivo_jar}`, jar], [planPath, jsonBytes(plan)], [reportPath, jsonBytes(report)]);
      const own = summary.texturas_originales || 0;
      const vanilla = report.validacion_visual?.referencias_minecraft?.length || 0;
      const label = `${summary.archivo_jar} · ${own} texturas originales · ${vanilla} referencias a Minecraft · ${summary.avisos} avisos`;
      jarLinks.push(addDownload(new Blob([jar], {type: "application/java-archive"}), summary.archivo_jar, label));
      if (vanilla) {
        const row = document.createElement("li");
        row.textContent = `${entrada}: algunos modelos usan texturas de Minecraft. Consulta validacion_visual en el informe.`;
        failures.append(row);
      }
      return {entrada, ...summary, estado: "convertido", plan: planPath, informe: reportPath};
    });
    entries.push(["informe-lote.json", jsonBytes({destino: "26.3", procesados: files.length, convertidos: ids.size, mods})]);
    const zipLink = addDownload(zip(entries), "PortCraft-lote.zip", "ZIP con JAR e informes");
    resultsPanel.hidden = false;
    const directDownload = files.length === 1 && jarLinks.length === 1;
    (directDownload ? jarLinks[0] : zipLink).click();
    failures.hidden = failures.childElementCount === 0;
    const detail = adaptations.length ? ` ${adaptations.join(" · ")}.` : "";
    const message = directDownload ? "Descarga del JAR iniciada." : "El ZIP incluye los planes y el informe.";
    batchStatus.textContent = `${ids.size} de ${files.length} convertidos. ${message}${detail}`;
  } catch (error) {
    batchStatus.textContent = error.message;
  } finally {
    sourcePicker.disabled = false;
    fallbackPicker.disabled = false;
    batchButton.disabled = files.length === 0;
  }
}

sourcePicker.addEventListener("change", () => {
  clearDownloads();
  batchButton.disabled = sourcePicker.files.length === 0;
  batchStatus.textContent = sourcePicker.files.length ? `${sourcePicker.files.length} archivos seleccionados.` : "";
  failures.hidden = true;
});
batchButton.addEventListener("click", runBatch);
