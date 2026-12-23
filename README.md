# MRGA: Multiplier Reuse via Gap Allocation

MRGA assigns idle cycles on the renderer’s multipliers to independent background tasks while preserving the pixel rate.

Companion data for **MRGA: Sharing DSP Blocks in Fixed-Rate FPGA Pipelines Through Cycle Stealing**.

This snapshot supports independent analysis of reported results on the Tang Nano 9K and a fresh host-side fixed-point rounding experiment. Hardware implementation files are private. No FPGA, serial port, vendor tools, or internet access are needed for the main analysis.

## Run

From this directory, use Python 3.10 or later.

```sh
python -B reproduce.py
```

The script checks SHA-256 checksums, recalculates the results below, and exits with a nonzero status if a check fails. Compare the console output with [expected.txt](expected.txt). For optional charts, install Matplotlib and run:

```sh
python -m pip install -r requirements.txt
python -B plot.py
```

The four PNGs in `output/` visualize the data with a new layout. They are not facsimiles of the manuscript figures.

## What to expect

| Experiment | Result | Evidence |
|---|---:|---|
| Active occupancy crossover | 66.33% | Linear fit over 10 simulated geometries |
| Timing closure | A 6/6, B 4/6, D 0/6, E 0/6, F 0/6, C v2 6/6, R5 v2 5/6 | 42 archived runs, failures included |
| Static S3 | 179.008 MMul/s | One simulated frame |
| Dynamic S3 | 187.072 MMul/s | Two simulated frames |
| Dynamic S3 on hardware | 179.798 MMul/s | Mean over three 720-frame trials |
| Board input under BIST | 1191.4 mW | Three manual readings at 5.18 V |
| Host rounding | 96 to 0 outliers | Q14 floor versus ties-to-even with two fractional bits |

See [METHODS.md](METHODS.md) for definitions, provenance and experimental limits. [中文说明](README.zh-CN.md)

## Scope

The public data let readers check calculations, counts, archived signatures and trends. Readers cannot rerun synthesis, place and route, formal proofs, RTL simulation or physical board measurements from this package. No RTL, bitstream, private test generator, proprietary reports, or programming interface is provided. Hash and signature equality are checks on the supplied records, not independent proof of all individual hardware products.

## Source release

During peer review, this repository contains selected experimental data and offline analysis tools. The FPGA implementation remains private. Upon formal acceptance of the accompanying paper, we will publish the complete MRGA source code in this repository under MITNC-1.0, including the RTL, simulation testbenches, verification scripts, and build instructions. Any third-party components that we cannot redistribute will be documented separately with instructions for obtaining them.

## License

The material in this release is available under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE). It excludes Anthropic and the other parties defined in the license. The terms apply to the files distributed here and do not grant rights to the unpublished implementation. See [LICENSE](LICENSE) for the full terms.

SPDX-License-Identifier: LicenseRef-MITNC-1.0
