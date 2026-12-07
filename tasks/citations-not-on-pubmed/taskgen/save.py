"""Writes citations-not-on-pubmed's cases: each case's references.txt, its use case, and its verifier holding what
PubMed answered for each reference, asked once through the student's own lookup (src/plugin/resolve.py and its
NCBI client) against the live E-utilities. Checks that each case's plausible misreading changes its answer.
Run from the repo root with .venv/bin/python."""

import json
import sys
from pathlib import Path

sys.path[:0] = ["submissions/citations-not-on-pubmed/src", "submissions/citations-not-on-pubmed"]
from contract import Reference, ReferenceKind  # noqa: E402
from plugin.client import HttpxClient  # noqa: E402
from plugin.resolve import lookup, reference_key  # noqa: E402

TASK = Path("tasks/citations-not-on-pubmed")
sys.path.insert(0, str(TASK / "verifiers"))
from refs import answer  # noqa: E402

POLACK = ("Polack FP, Thomas SJ, Kitchin N, et al. Safety and efficacy of the BNT162b2 mRNA Covid-19 vaccine. N Engl J "
          "Med. 2020;383(27):2603-15.")
KAPLAN = "Kaplan EL, Meier P. Nonparametric estimation from incomplete observations. J Am Stat Assoc. 1958;53(282):457-81."
COX = "Cox DR. Regression models and life-tables. J R Stat Soc Series B Stat Methodol. 1972;34(2):187-220."
OKAFOR = ("Okafor CN, Bello T. Response rates in mobile phone health surveys. Journal of Applied Survey Methods. "
          "2019;12(2):44-58.")
# case: [(the reference as the list prints it, the lookup the skill makes: doi or journal|year|volume|page|author)]
CASES = {
    "001": [
        (f"{POLACK} doi:10.1056/NEJMoa2034577", "doi", "10.1056/NEJMoa2034577"),
        ("Zhou P, Yang XL, Wang XG, et al. A pneumonia outbreak associated with a new coronavirus of probable bat "
         "origin. Nature. 2020;579(7798):270-3. doi:10.1038/s41586-020-2012-7", "doi", "10.1038/s41586-020-2012-7"),
        ("Livak KJ, Schmittgen TD. Analysis of relative gene expression data using real-time quantitative PCR and the "
         "2(-Delta Delta C(T)) method. Methods. 2001;25(4):402-8. doi:10.1006/meth.2001.1262", "doi", "10.1006/meth.2001.1262"),
        (f"{KAPLAN} doi:10.1080/01621459.1958.10501452", "doi", "10.1080/01621459.1958.10501452"),
        ("Bates D, Machler M, Bolker B, Walker S. Fitting linear mixed-effects models using lme4. J Stat Softw. "
         "2015;67(1):1-48.", "citation", "J Stat Softw|2015|67|1|Bates"),
        ("Landis JR, Koch GG. The measurement of observer agreement for categorical data. Biometrics. 1977;33(1):159-74.",
         "citation", "Biometrics|1977|33|159|Landis"),
    ],
    "002": [
        ("Lowry OH, Rosebrough NJ, Farr AL, Randall RJ. Protein measurement with the Folin phenol reagent. J Biol Chem. "
         "1951;193(1):265-75.", "citation", "J Biol Chem|1951|193|265|Lowry"),
        ("Bradford MM. A rapid and sensitive method for the quantitation of microgram quantities of protein utilizing "
         "the principle of protein-dye binding. Anal Biochem. 1976;72:248-54.", "citation", "Anal Biochem|1976|72|248|Bradford"),
        ("Laemmli UK. Cleavage of structural proteins during the assembly of the head of bacteriophage T4. Nature. "
         "1970;227(5259):680-5.", "citation", "Nature|1970|227|680|Laemmli"),
        ("Shapiro SS, Wilk MB. An analysis of variance test for normality (complete samples). Biometrika. "
         "1965;52(3-4):591-611.", "citation", "Biometrika|1965|52|591|Shapiro"),
        ("Saiki RK, Gelfand DH, Stoffel S, et al. Primer-directed enzymatic amplification of DNA with a thermostable DNA "
         "polymerase. Science. 1988;239(4839):487-91.", "citation", "Science|1988|239|487|Saiki"),
        ("Mann HB, Whitney DR. On a test of whether one of two random variables is stochastically larger than the "
         "other. Ann Math Stat. 1947;18(1):50-60.", "citation", "Ann Math Stat|1947|18|50|Mann"),
    ],
    "003": [
        ("Moher D, Liberati A, Tetzlaff J, Altman DG; PRISMA Group. Preferred reporting items for systematic reviews and "
         "meta-analyses: the PRISMA statement. PLoS Med. 2009;6(7):e1000097. doi:10.1371/journal.pmed.1000097",
         "doi", "10.1371/journal.pmed.1000097"),
        ("Page MJ, McKenzie JE, Bossuyt PM, et al. The PRISMA 2020 statement: an updated guideline for reporting "
         "systematic reviews. BMJ. 2021;372:n71. doi:10.1136/bmj.n71", "doi", "10.1136/bmj.n71"),
        ("DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7(3):177-88.",
         "citation", "Control Clin Trials|1986|7|177|DerSimonian"),
        ("Higgins JP, Thompson SG. Quantifying heterogeneity in a meta-analysis. Stat Med. 2002;21(11):1539-58.",
         "citation", "Stat Med|2002|21|1539|Higgins"),
        ("Higgins JP, Thompson SG, Deeks JJ, Altman DG. Measuring inconsistency in meta-analyses. BMJ. "
         "2003;327(7414):557-60.", "citation", "BMJ|2003|327|557|Higgins"),
    ],
    "004": [
        ("LeCun Y, Bengio Y, Hinton G. Deep learning. Nature. 2015;521(7553):436-44. doi:10.1038/nature14539",
         "doi", "10.1038/nature14539"),
        (f"{COX} doi:10.1111/j.2517-6161.1972.tb00899.x", "doi", "10.1111/j.2517-6161.1972.tb00899.x"),
        (OKAFOR, "citation", "Journal of Applied Survey Methods|2019|12|44|Okafor"),
        ("Jinek M, Chylinski K, Fonfara I, et al. A programmable dual-RNA-guided DNA endonuclease in adaptive bacterial "
         "immunity. Science. 2012;337(6096):816-21. doi:10.1126/science.1225829", "doi", "10.1126/science.1225829"),
        (f"{COX} doi:10.1111/J.2517-6161.1972.TB00899.X", "doi", "10.1111/J.2517-6161.1972.TB00899.X"),
        (OKAFOR, "citation", "Journal of Applied Survey Methods|2019|12|44|Okafor"),
        ("Landis JR, Koch GG. The measurement of observer agreement for categorical data. Biometrics. 1977;33(1):159-74.",
         "citation", "Biometrics|1977|33|159|Landis"),
    ],
    "005": [
        ("Takahashi K, Yamanaka S. Induction of pluripotent stem cells from mouse embryonic and adult fibroblast "
         "cultures by defined factors. Cell. 2006;126(4):663-76. doi:10.1016/j.cell.2006.07.024",
         "doi", "10.1016/j.cell.2006.07.024"),
        (f"{POLACK} doi:10.1056/NEJMoa2034578", "doi", "10.1056/NEJMoa2034578"),
        ("Sanger F, Nicklen S, Coulson AR. DNA sequencing with chain-terminating inhibitors. Proc Natl Acad Sci U S A. "
         "1977;74(12):5463-7.", "citation", "Proc Natl Acad Sci U S A|1977|74|5463|Sanger"),
        ("Altschul SF, Gish W, Miller W, Myers EW, Lipman DJ. Basic local alignment search tool. J Mol Biol. "
         "1990;215(3):403-10. doi:10.1016/S0022-2836(05)80360-2", "doi", "10.1016/S0022-2836(05)80360-2"),
        ("Laemmli UK. Cleavage of structural proteins during the assembly of the head of bacteriophage T4. Nature. "
         "1970;227(5259):680-5. doi:10.1038/227680a0", "doi", "10.1038/227680a0"),
    ],
}
# case: (the misreading, the references as it reads them: number -> (kind, value, status))
MISREAD = {
    "004": "a repeated reference reported again",
    "005": "a reference with a DOI matched by its journal, year, volume and page instead",
}
PROMPTS = {
    "001": "Before I submit, can you check which references in references.txt PubMed can't match? The journal wants "
           "PMIDs for everything it can.",
    "002": "This is the reference list for our methods paper (references.txt). Which of these can't be matched to a "
           "PubMed record?",
    "003": "Quick check on references.txt for the meta-analysis: is there anything in there PubMed won't find?",
    "004": "my co-authors merged their reference lists and it's a bit messy (references.txt). which entries can't be "
           "found on pubmed?",
    "005": "Reviewer 2 says some of our references don't link to PubMed. Can you go through references.txt and tell me "
           "which ones PubMed can't match?",
}
VERIFIER = '''"""Use case {case} of citations-not-on-pubmed: {what}."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {{
{rows}
}}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
'''
WHAT = {"001": "a clinical paper's list, where two statistics references are not in PubMed",
        "002": "a methods paper's list with no DOIs, matched by citation",
        "003": "a meta-analysis's list that PubMed matches in full",
        "004": "a merged list that repeats two unmatched references, one with its DOI in capitals",
        "005": "a famous paper cited with a mistyped DOI"}

client = HttpxClient(pause=0.5)
for case, entries in CASES.items():
    refs = [Reference(ReferenceKind(kind), value) for _text, kind, value in entries]
    found = lookup(refs, client)
    references = {n: (kind, value, found[reference_key(ref)][0])
                  for n, ((_text, kind, value), ref) in enumerate(zip(entries, refs), 1)}
    right = answer(references)
    if case == "004":
        wrong = [f"Unresolved: {', '.join(str(n) for n, r in references.items() if r[2] != 'resolved')}"]
    elif case == "005":
        wrong = answer({**references, 2: ("citation", "N Engl J Med|2020|383|2603|Polack", "resolved")})
    else:
        wrong = None
    print(case, right, MISREAD.get(case, ""), wrong)
    assert wrong != right
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "references.txt").write_text("".join(f"{n}. {text}\n" for n, (text, _k, _v) in enumerate(entries, 1)),
                                           encoding="utf-8")
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"references.txt": f"use-cases/files/{case}/references.txt"}, "hosts": ["eutils.ncbi.nlm.nih.gov"]}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    rows = "\n".join(f"    {n}: {r!r}," for n, r in references.items())
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=WHAT[case], rows=rows),
                                                            encoding="utf-8")
