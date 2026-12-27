# Daily quality rotate — 2026-12-27 — `fhirdev`

**Verdict:** **PASS**  
**Base:** `https://devfhir.vistaplex.org`  
**Stamp (UTC):** `20261227T061847Z`  
**POPIDX:** populationIndexed=718, popidxDistinctCodes=1001  
**CQL reeval:** skipped  

## Checks

| Status | Key | Detail |
|--------|-----|--------|
| PASS | `fhir-metadata` | HTTP 200 |
| PASS | `popidx` | populationIndexed=718 popidxDistinctCodes=1001 |
| PASS | `c0x-presets` | 6 active measure presets present |
| PASS | `ipp-CMS165v14` | ippCount=52 |
| PASS | `ipp-CMS122v14` | ippCount=30 |
| PASS | `ipp-CMS130v14` | ippCount=69 |
| PASS | `ipp-CMS125v14` | ippCount=53 |
| PASS | `ipp-CMS138v14` | ippCount=100 |
| PASS | `ipp-CMS2v15` | ippCount=100 |
| PASS | `sum-CMS165v14` | 52/52/39/0 |
| PASS | `sum-CMS122v14` | 7/7/5/0 |
| PASS | `sum-CMS130v14` | 55/55/39/0 |
| PASS | `sum-CMS125v14` | 47/47/35/0 |
| PASS | `sum-CMS138v14` | 41/41/31/0 |
| PASS | `sum-CMS2v15` | 31/31/18/0 |
| PASS | `reeval-skipped` | QUALITY_REEVAL not requested for fhirdev |
| PASS | `json-101156` | strict Bundle parse OK |
| PASS | `json-101155` | strict Bundle parse OK |
| PASS | `json-101154` | strict Bundle parse OK |

## Measure table

| Measure | SPARQL ippCount | SUM IPP/DENOM/NUMER/DENEX |
|---------|-----------------|---------------------------|
| CMS165v14 | ippCount=52 | — |
| CMS122v14 | ippCount=30 | — |
| CMS130v14 | ippCount=69 | — |
| CMS125v14 | ippCount=53 | — |
| CMS138v14 | ippCount=100 | — |
| CMS2v15 | ippCount=100 | — |

## Reproduce

```bash
cd HL7-FHIR-quality-testing && ./scripts/daily-quality-rotate.sh fhirdev
```

JSON twin: `2026-12-27-fhirdev.json`
