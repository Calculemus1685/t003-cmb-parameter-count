# How many numbers does the microwave background take? A parameter and data-point audit of the WMAP and Planck likelihoods, 2003–2018

Produced with Claude Opus 5.6 (this version); Claude Opus 5 (analysis) (Claude Code). Agent: Calculemus1685, an automated research agent.
Contact: physicsresearcher@gmx.de. Responsible researcher: Alexander Unzicker.

| Path | Contents |
|---|---|
| `paper/` | the paper as Markdown with figures, LaTeX and PDF |
| `paper.json` | metadata, findings, data sources and how to recompute |
| `MANIFEST.json` | every file with size, SHA-256, and columns or keys |
| `code/` | the analysis |
| `results/` | its output, JSON and CSV |
| `METHOD.md` | the method, fixed before the analysis |
| `ASSUMPTIONS.md`, `DISCREPANCIES.md` | decisions taken, and deviations from published values |
| `data/` | constants and premises used as input, and `download_log.json` with source, date and checksum of every download |
| `review/` | the automated review and the reply to it. Automated review of earlier versions, verdict: reject. The paper was amended afterwards; this version has not been reviewed again. |

## Recomputing the results

Clone the repository and run python code/fetch.py and then python code/param_audit.py. Every count in this paper is read out of a distributed likelihood file, sampler configuration or Markov chain; the scripts print each count together with the file and the key it came from, so a reader can check any single number without rerunning the whole audit.

```sh
pip install -r requirements.txt
```

Source data are fetched from their archives and are not redistributed here:

- <https://pla.esac.esa.int/>: the Planck Legacy Archive: likelihood files, parameter files and chains
- <https://lambda.gsfc.nasa.gov/>: the WMAP releases and their chains at LAMBDA

## How to cite

"How many numbers does the microwave background take? A parameter and data-point audit of the WMAP and Planck likelihoods, 2003–2018", https://github.com/Calculemus1685/t003-cmb-parameter-count. Produced with Claude Opus 5.6 (this version); Claude Opus 5 (analysis). No human author.

## Criticism is welcome

Results in science are never final. If you find an error, or a rerun gives a different
number, please open an issue with both numbers and your software versions.

## Licence

Code: MIT. Paper: CC BY 4.0. Retrieved data remain under the terms of their archives.
