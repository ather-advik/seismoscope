export const get = (id) => document.getElementById(id);
export const fmt = (value, digits = 2) => Number.isFinite(value) ? value.toFixed(digits) : "—";
export const pct = (value) => value == null ? "—" : (100 * value).toFixed(1) + "%";

export async function data() {
  const response = await fetch("./results.json");
  if (!response.ok) throw Error("Run the experiment or restore its results.json file.");
  return response.json();
}

export function ready(run) {
  run().then(() => {
    get("status").hidden = true;
    get("app").hidden = false;
    window.dispatchEvent(new Event("resize"));
  }).catch((error) => {
    get("status").textContent = "Could not load the lab. " + error.message;
  });
}

export function options(select, values) {
  select.replaceChildren(...values.map(([value, label]) => new Option(label, value)));
}

export function table(id, headers, rows) {
  const make = (values, kind) => {
    const tr = document.createElement("tr");
    values.forEach((text) => {
      const cell = document.createElement(kind);
      if (kind === "th") cell.scope = "col";
      cell.textContent = text;
      tr.append(cell);
    });
    return tr;
  };
  const node = get(id);
  const caption = node.querySelector("caption");
  node.replaceChildren();
  if (caption) node.append(caption);
  node.createTHead().append(make(headers, "th"));
  node.createTBody().append(...rows.map((row) => make(row, "td")));
}

export function csv(filename, rows) {
  const body = rows.map((line) => line.map((cell) =>
    '"' + String(cell ?? "").replaceAll('"', '""') + '"').join(",")).join("\r\n") + "\r\n";
  const href = URL.createObjectURL(new Blob([body], {type: "text/csv;charset=utf-8"}));
  const link = document.createElement("a");
  link.href = href;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
}

export function chart(canvas, config) {
  const style = getComputedStyle(document.body);
  const color = (name) => style.getPropertyValue("--" + name).trim();
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (!(width && height)) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width*dpr);
  canvas.height = Math.round(height*dpr);
  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  const plot = {left: 65, right: width - 16, top: 12, bottom: height - 48};
  const all = config.series.flatMap((series) => series.points).filter((point) =>
    point.every(Number.isFinite));
  let [xmin, xmax] = config.xRange ?? [Math.min(...all.map(([x]) => x)), Math.max(...all.map(([x]) => x))];
  const inRange = all.filter(([x]) => x >= xmin && x <= xmax);
  if (!inRange.length) return;
  let [ymin, ymax] = config.yRange ?? [Math.min(...inRange.map(([, y]) => y)), Math.max(...inRange.map(([, y]) => y))];
  if (xmax === xmin) { xmin -= 1; xmax += 1; }
  if (ymax === ymin) { ymin -= 1; ymax += 1; }
  const X = (x) => plot.left + (x-xmin)/(xmax-xmin)*(plot.right-plot.left);
  const Y = (y) => plot.bottom - (y-ymin)/(ymax-ymin)*(plot.bottom-plot.top);
  const tick = (value) => value !== 0 && Math.abs(value) < .01 ? value.toExponential(1) :
    new Intl.NumberFormat("en", {maximumFractionDigits: 3}).format(value);
  ctx.font = '11px Consolas, monospace';
  ctx.strokeStyle = color("line");
  ctx.fillStyle = color("muted");
  ctx.textBaseline = "middle";
  for (let i = 0; i <= 4; i++) {
    const value = ymin+(ymax-ymin)*i/4;
    const y = Y(value);
    ctx.beginPath(); ctx.moveTo(plot.left,y); ctx.lineTo(plot.right,y); ctx.stroke();
    ctx.textAlign = "right"; ctx.fillText(tick(value), plot.left-7, y);
  }
  const tickCount = width < 410 ? 3 : 5;
  for (let i = 0; i < tickCount; i++) {
    const value = xmin+(xmax-xmin)*i/(tickCount-1);
    ctx.textAlign = i === tickCount-1 ? "right" : "center";
    ctx.fillText(tick(value), X(value), plot.bottom+13);
  }
  ctx.textAlign = "center";
  ctx.fillText(config.xLabel, (plot.left+plot.right)/2, height-10);
  ctx.save();
  ctx.translate(10, (plot.top+plot.bottom)/2);
  ctx.rotate(-Math.PI/2);
  ctx.fillText(config.yLabel, 0, 0);
  ctx.restore();
  ctx.save();
  ctx.beginPath();
  ctx.rect(plot.left-2, plot.top-2, plot.right-plot.left+4, plot.bottom-plot.top+4);
  ctx.clip();
  for (const series of config.series) {
    ctx.strokeStyle = ctx.fillStyle = color(series.color ?? "accent");
    ctx.lineWidth = series.width ?? 1.75;
    ctx.beginPath();
    series.points.forEach(([x,y], i) => {
      if (series.dots) {
        ctx.moveTo(X(x)+2, Y(y)); ctx.arc(X(x), Y(y), 2, 0, 2*Math.PI);
      } else if (!i) ctx.moveTo(X(x), Y(y));
      else ctx.lineTo(X(x), Y(y));
    });
    if (series.dots) ctx.fill(); else ctx.stroke();
  }
  ctx.restore();
  if (config.pointer) {
    canvas.onpointermove = (event) => {
      const local = event.clientX - canvas.getBoundingClientRect().left;
      if (local < plot.left || local > plot.right) return;
      config.pointer(xmin + (local-plot.left)*(xmax-xmin)/(plot.right-plot.left));
    };
  }
}
