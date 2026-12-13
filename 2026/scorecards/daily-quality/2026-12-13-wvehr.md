# Daily quality rotate — 2026-12-13 — `wvehr`

**Verdict:** **PASS**  
**Base:** `https://fhir.vistaplex.org`  
**Stamp (UTC):** `20261213T051821Z`  
**POPIDX:** populationIndexed=24, popidxDistinctCodes=558  
**CQL reeval:** skipped  

## Checks

| Status | Key | Detail |
|--------|-----|--------|
| PASS | `fhir-metadata` | HTTP 200 |
| PASS | `popidx` | populationIndexed=24 popidxDistinctCodes=558 |
| PASS | `c0x-presets` | 6 active measure presets present |
| PASS | `ipp-CMS165v14` | ippCount=10 |
| PASS | `ipp-CMS122v14` | ippCount=1 |
| PASS | `ipp-CMS130v14` | ippCount=10 |
| PASS | `ipp-CMS125v14` | ippCount=7 |
| PASS | `ipp-CMS138v14` | ippCount=16 |
| PASS | `ipp-CMS2v15` | ippCount=16 |
| PASS | `sum-CMS165v14` | 5/5/5/0 |
| PASS | `sum-CMS122v14` | 3/3/1/0 |
| PASS | `sum-CMS130v14` | 9/9/2/0 |
| PASS | `sum-CMS125v14` | 6/6/3/0 |
| PASS | `sum-CMS138v14` | 12/12/9/0 |
| PASS | `sum-CMS2v15` | 13/13/12/0 |
| PASS | `reeval-skipped` | QUALITY_REEVAL not requested for wvehr |
| PASS | `json-13` | strict Bundle parse OK |
| PASS | `json-12` | strict Bundle parse OK |
| PASS | `json-11` | strict Bundle parse OK |

## Measure table

| Measure | SPARQL ippCount | SUM IPP/DENOM/NUMER/DENEX |
|---------|-----------------|---------------------------|
| CMS165v14 | ippCount=10 | — |
| CMS122v14 | ippCount=1 | — |
| CMS130v14 | ippCount=10 | — |
| CMS125v14 | ippCount=7 | — |
| CMS138v14 | ippCount=16 | — |
| CMS2v15 | ippCount=16 | — |

## Reproduce

```bash
cd HL7-FHIR-quality-testing && ./scripts/daily-quality-rotate.sh wvehr
```

JSON twin: `2026-12-13-wvehr.json`
