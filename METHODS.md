# Experimental methods and data dictionary

All inputs are flat CSV files in `data/`. Counters and point coordinates are integers. Frequency is in MHz, slack in ns and throughput in millions of multiplications per second. The tables contain selected measurements and test inputs. No fields are recovered from the manuscript PDF.

## Timing and ablation (Tables II and III)

- `timing.csv` contains the six placement/routing combinations per design from archived Gowin V1.9.11.03 sweeps on the GW1NR-9C. A is render-only, B and D add one and two DSP blocks, E uses LUT multipliers, F uses a doubled clock, C_v2 is the sharing core and R5_v2 includes the host interface and self-test. A, B and D use the baseline comparison archive. C_v2, R5_v2, E and F use subsequent sweeps. BSRAM counts for these four designs are design-level allocations from report summaries.
- A run passes if its reported slack is nonnegative and its violation count is zero. The target pixel clock is 74.25 MHz. For F, compare fast_mhz with 148.5 MHz. NA means no doubled clock. Never pair the best frequency of one run with the logic-slice count of a different run. Use the config column to join metrics. The R5 board measurement build is a separate revision from R5_v2.
- `ablation.csv` reports only the p0r1 timing portion of Table III, in manuscript row order (base followed by abl1–abl6). Functional behavior requires the private test environment.

## Simulation (Figs. 2–4)

- `geometry.csv` lists active shadow occupancy in percentage points, background issue counts, ideal free slots estimated from active pixels and reported throughput. For each frame compute issues × 60 / 1e6. Fit the archived rounded rates against rounded occupancy by ordinary least squares, then solve for 148.5 MMul/s. The ideal line is 297 − 2.21184 x, with x in percentage points. Actual pipeline ownership can differ from the pixel estimate.
- `validation.csv` contains 10 geometry and 12 stress-test summaries. Compare idle and loaded pixel hashes at each width, sum checked products and inspect reported errors, duplicates and drops. Raw pixels and products are excluded.
- `workload.csv` contains the archived W1 simulation counts. Compute products × 74.25 / cycles. `static.csv` contains frame 2 from the baseline competition suite. S1 is idle, S2 has shadows disabled and S3 has shadows enabled. Rows tagged C belong to the original comparison suite. Simulated rates do not imply timing closure.
- `dynamic.csv` combines a two-frame RTL test and three separate board windows with dynamic shadows, seed 0xCAFEBABE. Each frame contains 1,237,500 pixel periods and four lanes. Check that render + issues + unused equals 4,950,000 × frames, that all issued products return, and that unused = 12. Reclaimed fraction = issues / (issues + unused). Each obs column is a measured signature and each ref column is an independently archived software reference for the corresponding lane. The public script compares the records without regenerating the private reference stream.

## Host rounding experiment

`points.csv` contains 1,000 input triples regenerated from the published test settings (NumPy default_rng, seed 7425, uniform coordinates from −4096 to 4096, rounded to integers). The script applies the fixed Q14 rotation matrix in software. It skips squared input norms at or below 10,000. Compare floor division and round-to-nearest-even (rne) with zero through three output fractional bits. An outlier has absolute relative norm error at least 0.0003. `rounding.csv` is the archived reference. This experiment tests host normalization independently of the FPGA.

## Board power (Table IV)

`power.csv` records USB input readings with 720p60 dynamic shadows. A used p0r1 and B used p1r0 with local stimulus. R5 was measured idle and under S3 self-test in each trial. For R5, match trial IDs with the board rows of dynamic.csv. Each observation lasted about 8 s, centered within the 12 s run for loaded R5. Compute mW as volts × milliamps. Divide mean R5 throughput by mean loaded board watts to estimate whole-board efficiency. Each 10 mA display step corresponds to 51.8 mW. Three readings and differing stimuli cannot establish a power advantage.

## Integrity

SHA256SUMS covers the ten input CSVs with LF line endings. It detects file changes relative to this snapshot. It cannot authenticate the hardware measurements. Only published experiment groups are covered. Earlier development runs and unrelated board sessions are outside this dataset.
