export const filters=[["band", "Bandpass"], ["view", "Display"]];
export function makeStates(data) {
return data.states.flatMap((s)=>["Waveform","Spectrum","Station and epicenter"].map((view)=>({...s,view})));
}
export function describe(state,data,fmt) {
const spectrum = state.view==="Spectrum", geometry=state.view==="Station and epicenter";
const filtered=state.time.map((t,i)=>[t,state.counts[i]]);
const typical = Math.max(...state.counts.map(Math.abs));
const series = spectrum ? [{label:"Welch PSD",points:state.frequency.map((f,i)=>[f,Math.log10(Math.max(1e-30,state.psd[i]))])}]
: geometry ? [{label:"Station",dots:true,points:[[data.station_lat_lon[1],data.station_lat_lon[0]]]},
{label:"Epicenter",color:"alt",dots:true,points:[[data.event_lat_lon[1],data.event_lat_lon[0]]]}]
: [{label:"Filtered trace",points:filtered},{label:"Modeled P",color:"alt",points:[[state.p_marker_s,-typical],[state.p_marker_s,typical]]},
{label:"Modeled S",color:"alt",points:[[state.s_marker_s,-typical],[state.s_marker_s,typical]]}];
return {series,xLabel:spectrum?"Frequency (Hz)":geometry?"Longitude (deg)":"Elapsed time (s)",yLabel:spectrum?"log10 PSD (counts²/Hz)":geometry?"Latitude (deg)":"Filtered counts",
items:[["Sample rate",data.sampling_hz+" Hz"],["P estimate",fmt(state.p_marker_s,1)+" s"],["S estimate",fmt(state.s_marker_s,1)+" s"]],
headers:["Window scorer","Injected peak scale","Recovered","Null alarms","Windows per class"],rows:data.injection.map(r=>[r.method,r.amplitude,r.recovered,r.false_alarms,r.windows]),
note:"Source and station are separated by "+fmt(data.arc_degrees,2)+" degrees. Phase lines are model predictions. Scorer results are from disjoint windows in one pre-event trace with artificial additions."};
}
