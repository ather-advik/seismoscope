import {get,fmt,data,ready,options,table,csv,chart} from "./lab.js";
import {filters,makeStates,describe} from "./profile.js";

ready(async () => {
  const payload = await data();
  const states = makeStates(payload);
  const controls = filters.map(([key,label]) => {
    const wrapper = document.createElement("label");
    const select = document.createElement("select");
    select.id = "selector-" + key;
    wrapper.htmlFor = select.id;
    wrapper.append(label, select);
    options(select, [...new Set(states.map((s)=>s[key]))].map(value=>[value,value]));
    get("filters").append(wrapper);
    return [key,select];
  });
  let active;
  function render() {
    const state = states.find((s) => controls.every(([key,control]) => String(s[key]) === control.value));
    if (!state) {
      get("state-status").textContent = "This parameter combination has no recorded run.";
      get("export").disabled = true;
      return;
    }
    get("state-status").textContent = "";
    get("export").disabled = false;
    active = describe(state,payload,fmt);
    const items = active.items.map(([label,value]) => {
      const cell = document.createElement("div");
      const term = document.createElement("dt");
      const desc = document.createElement("dd");
      term.textContent=label;
      desc.textContent=value;
      cell.append(term,desc);
      return cell;
    });
    get("stats").replaceChildren(...items);
    get("chart-caption").textContent=active.series.map(s=>s.label).join(" · ");
    chart(get("chart"),active);
    get("lab-note").textContent=active.note;
    table("metrics",active.headers,active.rows);
  }
  for (const [,control] of controls) control.addEventListener("input",render);
  get("export").addEventListener("click",() => {
    csv("experiment-view.csv",[["series",active.xLabel,active.yLabel],
      ...active.series.flatMap(s=>s.points.map(([x,y])=>[s.label,x,y]))]);
  });
  window.addEventListener("resize",render);
  render();
});
