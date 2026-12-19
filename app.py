import json
import gradio as gr
from omega_rsi_lab import run_batch

def launch(seed, runs, budget):
    report = run_batch(int(seed), int(runs), int(budget))
    summary = {k: v for k, v in report.items() if k != "results"}
    rows = []
    for r in report["results"]:
        rows.append({
            "experiment": r["experiment_id"],
            "decision": r["decision"],
            "baseline loss": round(r["baseline_loss"], 4),
            "candidate loss": round(r["candidate_loss"], 4),
            "paired gain": round(r["mean_paired_gain"], 4),
            "95% CI": [round(x, 4) for x in r["ci95"]],
            "verification SHA-256": r["verification_digest"][:16]
        })
    return summary, rows, json.dumps(report, indent=2)

with gr.Blocks(title="GENESISMIND OMEGA — RSI Lab 2.0") as demo:
    gr.Markdown("# 🧠 GENESISMIND OMEGA\n## Recursive Self-Improvement Laboratory 2.0")
    gr.Markdown("Bounded synthetic policy search with independent verification, explicit parameter constraints, and an auditable experiment report. This demo does not execute generated code or modify its own source.")
    with gr.Row():
        seed = gr.Number(value=20261219, precision=0, label="Master seed")
        runs = gr.Slider(5, 100, value=20, step=5, label="Independent runs")
        budget = gr.Slider(10, 500, value=160, step=10, label="Candidates per run")
    button = gr.Button("Run reproducible experiment batch", variant="primary")
    summary = gr.JSON(label="Aggregate results")
    table = gr.JSON(label="Per-run verification results")
    raw = gr.Code(label="Full experiment record", language="json")
    button.click(launch, [seed, runs, budget], [summary, table, raw])
    gr.Markdown("### Research integrity\nPromotions are based on paired held-out task instances and a confidence-interval gate. The current normal approximation is exploratory; use paired bootstrap intervals, multiplicity correction, and preregistered task families before publication. A positive result on this toy benchmark is not evidence of AGI, consciousness, or broad autonomous self-improvement.")
demo.launch()
