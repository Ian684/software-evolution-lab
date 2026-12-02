"""Stable text, CSV, HTML, and offline Studio renderers."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import Any

from .core import LabError, MAX_REPORT, canonical_bytes


def _validate_report(report: Any) -> None:
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        raise LabError("report must be a schema_version 1 object")
    if report.get("mode") == "run":
        required = {"dataset_digest", "config_digest", "config", "seed", "arm",
                    "environments", "births", "generations", "phase_champions",
                    "held_out", "total_vm_steps"}
        if not required.issubset(report):
            raise LabError("run report is missing required fields")
        runs = [report]
    elif report.get("mode") == "experiment":
        required = {"dataset_digest", "config_digest", "config", "seeds", "arms",
                    "runs", "paired", "total_vm_steps"}
        if not required.issubset(report) or not isinstance(report["runs"], list):
            raise LabError("experiment report is missing required fields")
        runs = report["runs"]
    else:
        raise LabError("unknown report mode")
    if not isinstance(report.get("config"), dict):
        raise LabError("report config must be an object")
    for run in runs:
        if not isinstance(run, dict) or run.get("arm") not in ("evolve", "random", "frozen"):
            raise LabError("report contains an invalid run")
        if not isinstance(run.get("generations"), list) or not isinstance(
                run.get("births"), list) or not isinstance(
                run.get("phase_champions"), list) or not isinstance(
                run.get("held_out"), list):
            raise LabError("report run has invalid generation or lineage data")
        birth_ids = []
        for birth in run["births"]:
            if (not isinstance(birth, dict) or type(birth.get("id")) is not int
                    or birth["id"] < 0 or not isinstance(birth.get("parents"), list)
                    or any(type(parent) is not int or parent < 0
                           for parent in birth["parents"])):
                raise LabError("report contains a malformed birth ID")
            birth_ids.append(birth["id"])
        ids = set(birth_ids)
        if len(ids) != len(run["births"]):
            raise LabError("report contains duplicate or malformed birth IDs")
        if any(parent not in ids for birth in run["births"] for parent in birth["parents"]):
            raise LabError("report lineage references an unknown parent")
        for generation in run["generations"]:
            if not isinstance(generation, dict) or not isinstance(
                    generation.get("individuals"), list) or not isinstance(
                    generation.get("summary"), dict):
                raise LabError("report contains malformed generation data")
            for name in ("best_flow", "best_tardiness", "best_steps",
                         "median_flow", "median_tardiness", "median_steps"):
                if name not in generation["summary"]:
                    raise LabError("report generation summary is incomplete")
            for name in ("median_flow", "median_tardiness", "median_steps"):
                value = generation["summary"][name]
                if (not isinstance(value, dict)
                        or type(value.get("numerator")) is not int
                        or type(value.get("denominator")) is not int
                        or value["denominator"] <= 0):
                    raise LabError("report generation summary has an invalid median")
            for individual in generation["individuals"]:
                if (not isinstance(individual, dict)
                        or type(individual.get("id")) is not int
                        or individual["id"] not in ids
                        or not isinstance(individual.get("digest"), str)
                        or not isinstance(individual.get("genome"), list)
                        or not isinstance(individual.get("objectives"), list)
                        or len(individual["objectives"]) != 4
                        or any(type(value) is not int for value in individual["objectives"])
                        or not isinstance(individual.get("signature"), str)
                        or not isinstance(individual.get("species"), str)):
                    raise LabError("generation references an unknown individual")
        for champion in run["phase_champions"]:
            if (not isinstance(champion, dict) or type(champion.get("id")) is not int
                    or champion["id"] not in ids
                    or not isinstance(champion.get("genome"), list)
                    or not isinstance(champion.get("digest"), str)):
                raise LabError("report contains a malformed phase champion")
        for held_out in run["held_out"]:
            if (not isinstance(held_out, dict)
                    or type(held_out.get("phase")) is not int
                    or not isinstance(held_out.get("environment"), str)
                    or not isinstance(held_out.get("workload"), str)
                    or not isinstance(held_out.get("result"), dict)
                    or any(type(held_out["result"].get(metric)) is not int
                           for metric in ("flow", "tardiness"))):
                raise LabError("report contains malformed held-out data")


def _json(report: Any) -> str:
    _validate_report(report)
    encoded = json.dumps(report, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False)
    if len(encoded.encode("utf-8")) + 1 > MAX_REPORT:
        raise LabError("report exceeds 16 MiB limit")
    return encoded + "\n"


def _summary(report: dict[str, Any]) -> str:
    lines = ["Software Evolution Lab 0.1.0", f"Mode: {report['mode']}",
             f"Dataset SHA-256: {report.get('dataset_digest', 'not recorded')}",
             f"Total VM steps: {report.get('total_vm_steps', 0)}"]
    if report["mode"] == "run":
        lines += [f"Arm: {report['arm']}", f"Seed: {report['seed']}",
                  f"Generations: {len(report['generations'])}",
                  f"Validation phase champions: {len(report['phase_champions'])}",
                  f"Held-out workload records: {len(report['held_out'])}",
                  "Held-out data are synthetic, frozen fixtures and were not used for selection."]
    else:
        lines += [f"Seeds: {', '.join(str(s) for s in report['seeds'])}",
                  f"Runs retained: {len(report['runs'])} (including all controls)",
                  f"Paired held-out environment comparisons: {len(report['paired'])}",
                  "No significance claims; held-out data are synthetic fixtures."]
        for row in report.get("paired", []):
            metrics = row["metrics"]
            lines.append(
                f"seed {row['seed']} / {row['environment']}: "
                f"flow evolve={metrics['evolve']['flow']}, random={metrics['random']['flow']}, "
                f"frozen={metrics['frozen']['flow']}; "
                f"tardiness evolve={metrics['evolve']['tardiness']}, "
                f"random={metrics['random']['tardiness']}, "
                f"frozen={metrics['frozen']['tardiness']}")
    return "\n".join(lines) + "\n"


CSV_COLUMNS = ("seed", "arm", "generation", "phase", "environment",
               "best_flow", "median_flow_numerator", "median_flow_denominator",
               "best_tardiness", "median_tardiness_numerator",
               "median_tardiness_denominator", "best_steps",
               "median_steps_numerator", "median_steps_denominator",
               "species_count", "distinct_genomes", "front_size", "vm_steps",
               "cumulative_vm_steps")


def _csv(report: dict[str, Any]) -> str:
    _validate_report(report)
    runs = [report] if report["mode"] == "run" else report["runs"]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for run in runs:
        for generation in run["generations"]:
            summary = generation["summary"]
            row = {
                "seed": run["seed"], "arm": run["arm"],
                "generation": generation["index"], "phase": generation["phase"],
                "environment": generation["environment"],
                "best_flow": summary["best_flow"],
                "median_flow_numerator": summary["median_flow"]["numerator"],
                "median_flow_denominator": summary["median_flow"]["denominator"],
                "best_tardiness": summary["best_tardiness"],
                "median_tardiness_numerator": summary["median_tardiness"]["numerator"],
                "median_tardiness_denominator": summary["median_tardiness"]["denominator"],
                "best_steps": summary["best_steps"],
                "median_steps_numerator": summary["median_steps"]["numerator"],
                "median_steps_denominator": summary["median_steps"]["denominator"],
                "species_count": generation["species_count"],
                "distinct_genomes": generation["distinct_genomes"],
                "front_size": generation["front_size"],
                "vm_steps": generation["vm_steps"],
                "cumulative_vm_steps": generation["cumulative_vm_steps"],
            }
            writer.writerow(row)
    return stream.getvalue()


def _static_html(report: dict[str, Any]) -> str:
    text = html.escape(_summary(report))
    data = html.escape(_json(report))
    return ("<!doctype html>\n<html lang=\"en\"><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>Evolution Lab report</title><style>"
            "body{font:16px system-ui;max-width:70rem;margin:2rem auto;padding:0 1rem}"
            "pre{white-space:pre-wrap;background:#f4f4f4;padding:1rem}</style>"
            f"<h1>Software Evolution Lab report</h1><pre>{text}</pre>"
            f"<details><summary>Validated report JSON</summary><pre>{data}</pre></details>"
            "</html>\n")


def render(report: Any, format: str = "json") -> str:
    _validate_report(report)
    if format == "json":
        return _json(report)
    if format == "text":
        return _summary(report)
    if format == "csv":
        return _csv(report)
    if format == "html":
        return _static_html(report)
    raise LabError(f"unknown output format: {format}")


def render_studio(report: Any) -> str:
    _validate_report(report)
    encoded = json.dumps(report, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False)
    if len(encoded.encode("utf-8")) > MAX_REPORT:
        raise LabError("studio report exceeds 16 MiB")
    safe = (encoded.replace("&", "\\u0026").replace("<", "\\u003c")
            .replace(">", "\\u003e").replace("\u2028", "\\u2028")
            .replace("\u2029", "\\u2029"))
    template = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evolution Studio — Software Evolution Lab</title>
<style>
:root{color-scheme:light dark;font:16px system-ui}body{max-width:1200px;margin:auto;padding:1rem}
label{display:inline-grid;gap:.3rem;margin:.5rem}select,input,button{font:inherit;padding:.45rem}
canvas{max-width:100%;border:1px solid #888}section{margin:1rem 0;padding:1rem;border:1px solid #888;border-radius:.5rem}
table{border-collapse:collapse;width:100%;display:block;overflow:auto}th,td{border:1px solid #888;padding:.35rem;text-align:left}
code{overflow-wrap:anywhere}.phase{font-weight:bold;color:#1769aa}#empty{padding:1rem}
</style></head><body>
<h1>Evolution Studio</h1><p>Offline inspection of recorded synthetic experiments. Test outcomes are held out and are not selection inputs.</p>
<div id="empty" hidden>No generation data is present in this report.</div>
<div id="controls"></div><section><h2>Selected generation</h2><p id="metrics" aria-live="polite"></p>
<canvas id="pareto" width="900" height="360" aria-label="Pareto scatter plot of flow and tardiness; cost shown in point labels"></canvas>
<canvas id="species" width="900" height="200" aria-label="Behavioral species counts and phase boundaries by generation"></canvas></section>
<section><h2>Lineage and genome</h2><label>Individual <select id="individual"></select></label><div id="lineage"></div><pre id="genome"></pre></section>
<section><h2>Held-out comparison</h2><div id="heldout">No held-out results recorded.</div></section>
<script id="report-data" type="application/json">__REPORT__</script>
<script>
"use strict";
const report=JSON.parse(document.getElementById("report-data").textContent);
const runs=report.mode==="run"?[report]:report.runs;
const controls=document.getElementById("controls");
const empty=document.getElementById("empty");
const arm=document.createElement("select"),seed=document.createElement("select"),gen=document.createElement("select");
function option(select,value,label){const node=document.createElement("option");node.value=String(value);node.textContent=label;select.appendChild(node);}
function labelFor(text,select){const l=document.createElement("label");l.textContent=text+" ";l.appendChild(select);controls.appendChild(l);}
const arms=[...new Set(runs.map(r=>r.arm))];for(const a of arms)option(arm,a,a);
const seeds=[...new Set(runs.map(r=>r.seed))];for(const s of seeds)option(seed,s,String(s));
labelFor("Arm",arm);labelFor("Seed",seed);labelFor("Generation",gen);
const selectedRun=()=>runs.find(r=>r.arm===arm.value&&String(r.seed)===seed.value);
function draw(canvas,points,color){const c=canvas.getContext("2d");c.clearRect(0,0,canvas.width,canvas.height);if(!points.length)return;
const maxX=Math.max(1,...points.map(p=>p.x)),maxY=Math.max(1,...points.map(p=>p.y));c.font="12px system-ui";c.fillStyle=color;
for(const p of points){const x=35+p.x/maxX*(canvas.width-60),y=canvas.height-25-p.y/maxY*(canvas.height-45);
c.beginPath();c.arc(x,y,4,0,Math.PI*2);c.fill();if(p.label)c.fillText(p.label,x+5,y-5);}}
function refresh(){const run=selectedRun(),records=run?run.generations:[],previous=gen.value;gen.replaceChildren();
for(const g of records)option(gen,g.index,"Gen "+g.index+" · phase "+g.phase+" · "+g.environment);
if(records.some(g=>String(g.index)===previous))gen.value=previous;
empty.hidden=records.length!==0;if(!records.length)return;
const g=records[Number(gen.value)||0],m=g.summary;
document.getElementById("metrics").textContent=`Phase ${g.phase} — ${g.environment}; best flow ${m.best_flow}, median flow ${m.median_flow.numerator}/${m.median_flow.denominator}; best tardiness ${m.best_tardiness}; species ${g.species_count}; distinct genomes ${g.distinct_genomes}; Pareto front ${g.front_size}; actual VM steps ${g.vm_steps}.`;
const pop=g.individuals;draw(document.getElementById("pareto"),pop.map(i=>({x:i.objectives[0],y:i.objectives[1],label:"cost "+i.objectives[2]})),"#2673b8");
const speciesCanvas=document.getElementById("species");
draw(speciesCanvas,records.map((x,i)=>({x:i,y:x.species_count,label:String(x.index)})),"#4a8f4a");
const speciesContext=speciesCanvas.getContext("2d");speciesContext.strokeStyle="#c65b2b";speciesContext.setLineDash([5,4]);
for(let i=1;i<records.length;i++)if(records[i].phase!==records[i-1].phase){const x=35+i/(records.length-1)*(speciesCanvas.width-60);speciesContext.beginPath();speciesContext.moveTo(x,10);speciesContext.lineTo(x,speciesCanvas.height-25);speciesContext.stroke();}
const chooser=document.getElementById("individual");chooser.replaceChildren();for(const i of pop)option(chooser,i.id,"birth "+i.id+" · "+i.digest.slice(0,8));
showIndividual();}
function showIndividual(){const run=selectedRun(),g=run&&run.generations[Number(gen.value)||0];if(!g)return;
const id=Number(document.getElementById("individual").value),item=g.individuals.find(x=>x.id===id);if(!item)return;
const birth=run.births.find(x=>x.id===id),children=run.births.filter(x=>x.parents.includes(id)).map(x=>x.id);
document.getElementById("lineage").textContent=`Birth ${id}; parents: ${(birth.parents||[]).join(", ")||"initial/parentless"}; offspring: ${children.join(", ")||"none recorded"}. Behavioral signature: ${item.signature}; species ${item.species}.`;
document.getElementById("genome").textContent=JSON.stringify(item.genome,null,2);}
for(const s of [arm,seed,gen])s.addEventListener("change",refresh);
document.getElementById("individual").addEventListener("change",showIndividual);
const held=document.getElementById("heldout"),rows=[];
for(const r of runs)for(const h of (r.held_out||[]))rows.push(`${r.arm} seed ${r.seed}, phase ${h.phase}, ${h.environment}/${h.workload}: flow ${h.result.flow}, tardiness ${h.result.tardiness}`);
held.textContent=rows.join("\n")||"No held-out results recorded.";
if(runs.length){refresh();}else empty.hidden=false;
</script></body></html>
"""
    return template.replace("__REPORT__", safe) + "\n"
